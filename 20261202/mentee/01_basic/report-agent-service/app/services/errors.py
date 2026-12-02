"""B-14/A-05: 원본 예외나 비밀번호를 HTTP 응답으로 반환하지 않는다."""
ERRORS = {
    'REPORT_NOT_FOUND': (404, '보고서를 찾을 수 없습니다.'),
    'REPORT_CONFLICT': (409, '보고서 Revision 또는 유형이 변경되었습니다. 다시 조회하세요.'),
    'WRITE_SCOPE_DENIED': (403, '현재 프로젝트에서 등록한 실습 보고서만 변경할 수 있습니다.'),
    'DB_SCHEMA_MISMATCH': (503, '기존 DB 스키마와 Day33 ERD의 쓰기 계약이 일치하지 않습니다.'),
    'INTERNAL_ERROR': (500, '서버 내부 처리 오류입니다.'),
    'VALIDATION_ERROR': (422, '입력 형식과 범위를 확인하세요.'),
    'RUN_NOT_FOUND': (404, '현재 프로세스에 해당 실행 기록이 없습니다.'),
    'DB_UNAVAILABLE': (503, '기존 report_agent_lab 연결·스키마·권한을 확인하세요.'),
    'GPU_UNAVAILABLE': (503, 'CUDA 장치를 확인하세요. CPU 자동 전환은 하지 않습니다.'),
    'EMBEDDING_UNAVAILABLE': (503, 'E5 로딩·추론 또는 유효 벡터 준비 상태를 확인하세요.'),
    'RERANKER_UNAVAILABLE': (503, 'Cross-Encoder 로딩·추론·VRAM을 확인하세요.'),
    'LLM_UNAVAILABLE': (503, 'LLM 키·모델·요청 제한·서비스 상태를 확인하세요.'),
    'LLM_TIMEOUT': (504, 'LLM 응답 시간이 초과되었습니다.'),
    'TOOL_CONTRACT_ERROR': (500, 'Tool 출력 또는 실행 기록 계약 위반입니다.'),
    'OUTPUT_CONTRACT_ERROR': (500, '모델 출력 형식 또는 출처 계약 위반입니다.'),
    'CONFIG_INVALID': (503, '환경 설정 범위를 확인하세요.'),
    'EXECUTION_LIMIT': (503, '서버 실행 예산을 초과했습니다.'),
    'NOT_IMPLEMENTED': (500, 'TODO 구현을 완료하세요.'),
}
class ServiceError(Exception):
    def __init__(self, code, reason=None, retryable=False, *, diagnostic=None):
        self.code = code
        self.http_status, self.message = ERRORS[code]
        self.reason = reason  # 서버가 정의한 안전한 분류값만 사용
        self.retryable = retryable
        self.diagnostic = diagnostic  # 내부 진단용 고정 상태/수치. envelope에는 포함하지 않는다.
        super().__init__(code)
    def envelope(self):
        details = {'reason': self.reason, 'retryable': self.retryable} if self.reason else {}
        return {'error': {'code': self.code, 'message': self.message, 'details': details}}


def llm_error(exc):
    if isinstance(exc, ServiceError):
        return exc
    # 원본 문자열을 읽거나 노출할 필요 없이 SDK 예외 종류 및 상태코드로 분류.
    name = type(exc).__name__
    code = getattr(exc, 'status_code', None)
    if name in ('APITimeoutError','TimeoutError','ReadTimeout','ConnectTimeout'):
        return ServiceError('LLM_TIMEOUT', 'timeout', True)
    if code in (401,403) or name == 'AuthenticationError':
        return ServiceError('LLM_UNAVAILABLE', 'authentication')
    if code == 429 or name == 'RateLimitError':
        return ServiceError('LLM_UNAVAILABLE', 'rate_limit', True)
    if isinstance(code,int) and code >= 500:
        return ServiceError('LLM_UNAVAILABLE', 'upstream_5xx', True)
    return ServiceError('LLM_UNAVAILABLE', 'provider_error')


# 강의용 진단: 고정된 설명과 코드 위치만 사용한다. HTTP 오류 규격은 변경하지 않는다.
from pathlib import Path
import re
import logging

# reason은 서버/검증기가 정의한 분류값이다. 원본 예외 메시지나 입력 데이터는 출력하지 않는다.
REASON_GUIDE = {
    'report_schema_mismatch': ('DB 스키마 검사', '기존 ERD와 실제 columns, defaults, FK CASCADE, vector(384)를 확인하세요. 자동 DDL을 실행하지 마세요.'),
    'report_detail_missing': ('상세 테이블 검사', 'reports와 해당 유형의 상세 테이블 연결이 누락되었습니다.'),
    'prompt_version_missing': ('Prompt 버전 검사', 'active_version_no에 해당하는 불변 버전 행이 없습니다.'),
    'report_write_failed': ('쓰기 트랜잭션', 'DB 권한·제약조건을 확인하세요. SQLAlchemy 오류 종류/SQLSTATE를 서버 로그에서 확인하세요. 원본 SQL/비밀은 숨깁니다.'),
    'report_missing': ('보고서 조회', '현재 report_id가 존재하는지 다시 조회하세요.'),
    'revision_conflict': ('동시성 검증', '현재 Revision을 다시 조회한 뒤 수정/삭제/인덱싱을 수행하세요.'),
    'category_immutable': ('보고서 유형 검사', '등록 이후 보고서 유형은 변경할 수 없습니다.'),
    'report_write_scope': ('실습 데이터 보호', '현재 프로젝트가 만든 제목 marker의 보고서만 수정·삭제·인덱싱 가능합니다.'),
    'origin_mismatch': ('HTTP Origin 검사', '같은 로컬 서버에서 제공한 화면으로 요청하세요.'),
    'write_scope_file': ('실습 범위 설정', 'outputs/write_scope.txt를 임의 변경하지 마세요. 기존 실습 보고서 관리용 값입니다.'),
    'report_title': ('제목 검사', '제목 길이 또는 예약된 실습 marker를 확인하세요.'),
    'db_write_opt_in_required': ('쓰기 동의', '신규 실습용 데이터 생성·수정·삭제 허가: --allow-db-write를 명시하세요.'),
    'report_http': ('CRUD HTTP 검사', '실제 HTTP 상태와 서버의 오류 코드/발생 위치를 확인하세요.'),
    'crud_db_mismatch': ('DB 대조 검사', 'API 응답과 독립 SQL의 원본/상세 필드/Revision/인덱싱 상태가 다릅니다.'),
    'crud_list_missing': ('목록 검사', '등록한 ID가 동일 유형/제목 검색 결과에 없습니다.'),
    'create_contract': ('신규 등록 검사', '신규 보고서는 revision=1, pending, embedding_fresh=false입니다.'),
    'update_contract': ('수정 검사', 'Revision 증가 및 pending, embedding_fresh=false를 확인하세요.'),
    'index_not_fresh': ('인덱싱 검사', '벡터·모델명·Hash·Revision·ready가 일치해야 합니다.'),
    'index_revision_mismatch': ('RAG 근거 버전 검사', '실제 반환한 Source의 Revision을 확인하세요.'),
    'cascade_remaining': ('삭제 무결성 검사', '연관 상세/Prompt 버전/임베딩 행이 남아 있습니다.'),
    'cleanup_scope': ('실습 정리 범위', '현재 테스트에서 등록한 ID와 제목인지 확인하세요. 기존 자료는 삭제하지 않습니다.'),
    'db_outside_changed': ('기존 데이터 보존 검사', '현재 실습 범위 외 테이블 row count/hash가 달라졌습니다. 외부 동시 수정도 확인하세요.'),
    'fixture_question': ('Fixture 질문', '제공된 대표 질문을 사용하세요. 자유 질의는 실제 서버에서 수행하세요.'),
    'invalid_model_json': ('LLM 응답 형식', '모델 응답은 JSON 객체 문자열이며 ModelAnswer의 필드·자료형 조건을 충족해야 한다. AIMessage.text와 status/answer/source_ids를 확인하세요.'),
    'agent_citation': ('Agent 출처 검증', '최종 answer의 RPT-ID와 source_ids가 일치해야 하며 실제 rag_search 근거만 허용된다. SQL 전용 요청은 빈 배열이다. app/agent.py의 SYSTEM과 app/services/validator.py의 citation_ids를 확인하세요.'),
    'rag_citation': ('RAG 출처 검증', 'RAG 답변의 인용과 source_ids가 실제 Context 출처와 일치하지 않는다. app/rag/pipeline.py의 RAG_PROMPT와 Context를 확인하세요.'),
    'rag_status_rule': ('RAG 상태 검증', 'RAG는 completed 또는 출처 없는 insufficient_evidence만 허용한다. incomplete 또는 근거 부족 상태의 출처 포함이 있는지 확인하세요. 발생 파일이 pipeline.py이면 RAG_PROMPT 및 상태 검사, rag_service.py이면 RagResult의 found/not_found 계약을 확인하세요.'),
    'missing_rag_citation': ('RAG 출처 검증', 'completed인 RAG 응답에 실제 출처가 없다. RAG_PROMPT 및 전달 근거를 확인하세요.'),
    'returned_citation': ('최종 API 출처 검증', '서버가 조합한 답변의 인용과 sources가 일치하지 않는다. finalize의 RAG 결과 조합을 확인하세요.'),
    'validation_flags': ('업무 검증', 'citations_match_context 또는 required_tools_observed가 False이다. 필요한 Tool과 실제 tool_trace를 대조하세요.'),
    'task_not_completed': ('업무 완료 검증', 'HTTP 요청 성공과 업무 완료는 다르다. status가 completed인지, 필수 Tool이 모두 found인지 확인하세요.'),
    'not_completed': ('업무 완료 검증', '업무 status가 completed가 아니다. tool_trace, tool_results 및 validation을 확인하세요.'),
    'required_tools': ('Tool 실행 검증', '필수 Tool의 성공 기록이 누락되었다. TaskSpec과 실제 tool_trace를 비교하세요.'),
    'unexpected_tool': ('Tool 실행 검증', '요청에 필요하지 않은 Tool이 실행 기록에 있다. TaskSpec 및 Scope를 확인하세요.'),
    'no_final_message': ('Agent 종료 검증', '마지막 AIMessage가 없거나 아직 Tool 호출이 남아 있다. 모델 호출·Tool 호출 한도를 확인하세요.'),
    'invalid_tool_output': ('Tool 출력 검증', 'Tool 결과가 해당 Pydantic 스키마 또는 status/ID/행 계약을 위반했다. app/services/validator.py의 check_tool_output을 확인하세요.'),
    'invalid_tool_call': ('Tool 호출 검증', '모델이 유효하지 않은 Tool 호출을 반환했다. Tool 인수 스키마와 모델 출력을 확인하세요.'),
    'message_execution_mismatch': ('실행 기록 검증', 'ToolMessage와 Ledger의 이름·인수·결과가 일치하지 않는다. trace_from_messages를 확인하세요.'),
    'missing_execution': ('실행 기록 검증', 'ToolMessage에 대응하는 서버 Ledger 기록이 없다.'),
    'unreturned_tool': ('실행 기록 검증', '요청한 Tool에 대응하는 결과가 누락되었다.'),
    'duplicate_call_id': ('실행 기록 검증', 'Tool 호출 ID가 중복되었거나 비어 있다.'),
    'unmatched_call_id': ('실행 기록 검증', '요청과 응답의 Tool 호출 ID가 일치하지 않는다.'),
    'dependency_order': ('순차 실행 검증', '제목 검색의 후속 모델 라운드에서 상세 조회해야 한다. RequestScope.refresh와 finalize를 확인하세요.'),
    'trace_order': ('순차 실행 검증', '제목 검색이 상세 조회보다 앞서 기록되지 않았다.'),
    'missing_dependency': ('순차 실행 검증', '성공한 제목 검색 또는 상세 조회 결과가 없다.'),
    'wrong_detail_id': ('순차 실행 검증', '후속 상세 조회 ID가 선행 제목 검색 첫 ID와 다르다.'),
    'detail_target': ('순차 실행 검증', '상세 조회 대상 ID가 요청 또는 선행 검색 결과와 다르다.'),
    'changed_target': ('순차 실행 검증', '반복 제목 검색의 첫 ID가 달라졌다.'),
    'changed_title_target': ('순차 실행 검증', '반복 제목 검색의 첫 ID가 달라졌다.'),
    'title_target_changed': ('순차 실행 검증', '선행 제목 검색의 첫 ID가 변경되었다.'),
    'task_scope': ('Tool 실행 범위', '현재 TaskSpec/RequestScope에서 허용하지 않는 Tool 또는 인수이다.'),
    'source_scope': ('RAG 검색 범위', '실제 RAG 출처가 요청한 ID 또는 Category 범위를 벗어났다.'),
    'source_changed': ('RAG 검색 범위', '동일 출처 ID의 revision 또는 메타데이터가 서로 다르다.'),
    'wrong_report_id': ('SQL 조회 범위', '조회 결과 ID가 요청한 ID와 다르다.'),
    'category_scope': ('SQL 조회 범위', 'SQL 결과의 Category가 요청 범위와 다르다.'),
    'title_scope': ('SQL 조회 범위', '제목 검색어 또는 반환 개수가 요청 범위와 다르다.'),
    'count_scope': ('SQL 조회 범위', '유형별 집계 결과의 Category 범위가 맞지 않는다.'),
    'rag_report_id': ('RAG 조회 대상', '실제 반환한 sources의 보고서 ID가 테스트 대상 ID와 다르다.'),
    'direct_rag_report': ('Direct RAG 검증', '업무 완료 상태 또는 보고서 ID가 기대값과 다르다.'),
    'direct_citation': ('Direct RAG 검증', 'Direct RAG 답변의 본문 인용과 sources가 불일치한다.'),
    'citation_contract': ('출처 검증', 'API answer의 RPT-ID와 sources가 일치하지 않는다.'),
    'citation': ('출처 검증', 'API answer의 RPT-ID와 sources가 일치하지 않는다.'),
    'citation_flag': ('출처 검증', '서버가 반환한 citations_match_context가 False이다.'),
    'sql_sources': ('출처 검증', 'SQL 전용 업무에서는 RAG sources가 비어 있어야 한다.'),
    'source_identity': ('출처 검증', 'source_id가 report_id와 RPT-번호 규칙에 맞지 않는다.'),
    'source_id': ('출처 검증', '반환한 RAG 보고서 ID가 기대 ID와 다르다.'),
    'db_result_mismatch': ('실제 DB 대조', 'API Tool 결과가 읽기 전용 DB 재조회 값과 다르다. DB 변경 또는 조회 구현을 확인하세요.'),
    'sql_answer_mismatch': ('SQL 답변 대조', '최종 answer의 정형 사실값이 실제 SQL 결과와 일치하지 않는다.'),
    'sql_result_coverage': ('SQL 결과 검증', 'SQL Tool 실행 기록과 구조화 결과의 호출 ID 집합이 다르다.'),
    'sql_trace_coverage': ('SQL 결과 검증', 'SQL Tool 실행 기록과 구조화 결과의 호출 ID 집합이 다르다.'),
    'trace_result': ('SQL 결과 검증', 'tool_trace와 tool_results의 Tool 이름 또는 상태가 다르다.'),
    'sql_trace': ('SQL 결과 검증', 'tool_trace와 tool_results의 Tool 이름 또는 상태가 다르다.'),
    'duplicate_sql_result': ('SQL 결과 검증', 'SQL 결과의 호출 ID가 중복되었다.'),
    'duplicate_trace': ('실행 기록 검증', 'Trace의 호출 ID가 중복되었다.'),
    'status_id': ('SQL 조회 대상', '상태 조회 대상 ID가 테스트 대상과 다르다.'),
    'keyword': ('제목 검색 검증', '실제 조회 검색어가 테스트 검색어와 다르다.'),
    'missing_status': ('부재 ID 검증', '존재하지 않는 ID의 업무 상태 또는 출처가 기대값과 다르다.'),
    'missing_trace': ('부재 ID 검증', '존재하지 않는 ID의 not_found Trace가 누락되었다.'),
    'unexpected_result': ('SQL 결과 검증', '지원하지 않는 Tool 결과가 반환되었다.'),
    'no_eligible_vectors': ('DB 사전 검사', '검색 적격 벡터가 없다. check_report_db의 eligible 및 embedding_fresh를 확인하세요.'),
    'invalid_vector': ('임베딩 검증', '쿼리 임베딩의 차원·유한값·정규화 조건을 확인하세요.'),
    'invalid_score': ('Reranker 검증', '재정렬 점수가 유한한 수인지 확인하세요.'),
    'invalid_score_count': ('Reranker 검증', '후보 개수와 재정렬 점수 개수가 일치하지 않는다.'),
    'rerank_changed_candidates': ('Reranker 검증', '재정렬 전후 후보 ID 집합이 다르다.'),
    'gpu_oom': ('GPU 메모리', 'GPU 메모리가 부족하다. 다른 GPU 프로세스 및 배치 크기를 확인하세요.'),
    'model_error': ('로컬 모델 실행', '임베딩/Reranker 로딩 또는 추론 중 실패했다. CUDA, 모델 캐시, SDK를 확인하세요.'),
    'invalid_rag_result': ('RAG 결과 검증', 'RAG 반환값이 RagResult 스키마를 충족하지 않는다.'),
    'query_id_scope': ('RAG 검색 범위', '원래 질문과 검색 질문의 보고서 ID 범위가 다르다.'),
    'rag_query_mismatch': ('RAG 결과 검증', '실행한 검색 질문과 반환한 query가 다르다.'),
    'rag_result_citation': ('RAG 결과 검증', '반환한 RAG 답변과 실제 출처가 일치하지 않는다.'),
    'rag_source_scope': ('RAG 검색 범위', '반환한 출처가 요청한 ID 또는 Category 범위를 벗어났다.'),
    'rag_sources_rule': ('RAG 결과 검증', 'RAG 결과 상태와 출처 존재 여부가 일치하지 않는다.'),
    'invalid_report_id': ('입력 검증', '보고서 ID의 정수 범위와 양수 조건을 확인하세요.'),
    'response_schema': ('API 응답 검증', '반환한 값이 response_model의 필수 필드 및 자료형 계약을 위반했다.'),
    'not_configured': ('LLM 설정', '.env의 LLM_MODEL 및 API 키 설정 여부를 확인하세요. 키를 출력하지 마세요.'),
    'authentication': ('LLM 인증', 'API 키의 유효성·접근 권한 및 사용 모델 설정을 확인하세요.'),
    'rate_limit': ('LLM 호출 제한', 'LLM 제공자의 사용량/속도 제한을 확인하세요.'),
    'upstream_5xx': ('LLM 제공자 오류', 'LLM 제공자 서버에서 오류가 반환되었다. 서비스 상태를 확인하세요.'),
    'provider_error': ('LLM SDK/제공자 오류', '모델 설정과 SDK 호환성을 확인하세요. 정확한 제공자 사유는 현재 분류로 확정할 수 없다.'),
    'timeout': ('LLM 응답 시간', 'LLM 요청 시간 초과. 모델 응답 시간 및 설정을 확인하세요.'),
    'tool_limit': ('실행 예산', '요청 단위 Tool 호출 상한에 도달했다.'),
    'model_limit': ('실행 예산', '요청 단위 모델 호출 상한에 도달했다.'),
    'agent_limit': ('실행 예산', 'LangChain 모델/Tool/Graph 반복 한도에 도달했다.'),
    'tool_budget': ('실행 예산 검증', 'Tool 호출 예약 수가 상한을 초과했다.'),
    'model_budget': ('실행 예산 검증', '모델 호출 예약 수가 상한을 초과했다.'),
    'usage_contract': ('실행량 검증', '사용량이 기록된 호출 수가 전체 모델 호출 수보다 많다.'),
    'latency_contract': ('실행 시간 검증', '실행 시간이 음수이다.'),
    'missing_packages': ('환경 검사', '필수 패키지가 설치되지 않았다. 앞서 출력된 패키지 목록을 확인하세요.'),
    'sdk_import_failed': ('환경 검사', 'SDK import가 실패했다. 현재 venv와 pip check 결과를 확인하세요.'),
    'report_ids': ('DB 사전 검사', '대상 보고서가 검색 적격이 아니거나 부재 ID가 실제로 존재한다. outputs/report_check.json을 확인하세요.'),
    'keyword_no_match': ('DB 사전 검사', '제목에 테스트 검색어가 포함된 보고서가 없다. --keyword 또는 DB 데이터를 확인하세요.'),
    'keyword_invalid': ('실행 인수 검사', '검색어는 공백 제거한 1~100자이며 큰따옴표와 줄바꿈을 포함하지 않아야 한다.'),
    'browser_safe_report_id': ('실행 인수 검사', '브라우저에서 정확하게 표현 가능한 양의 정수 ID를 사용하세요.'),
    'change_scope': ('보호 파일 검사', '보호 파일 또는 Frontend 구현 상태가 계약과 다르다. python -m tools.check_changes 결과를 확인하세요.'),
    'wrong_server': ('HTTP 서버 확인', '8000 포트에 다른 프로젝트의 서버가 실행 중이다. 현재 프로젝트에서 서버를 재시작하세요.'),
    'api_routes': ('HTTP 서버 확인', '필수 Agent 또는 RAG API 경로가 OpenAPI에 없다.'),
    'openapi': ('HTTP 서버 확인', 'OpenAPI 응답을 정상적으로 받지 못했다.'),
    'health_failed': ('HTTP 서버 준비 확인', '/health가 정상 응답을 반환하지 않았다. DB, CUDA, LLM 설정 및 서버 터미널을 확인하세요.'),
    'baseline_http': ('Baseline HTTP 호출', 'Agent API가 HTTP 200을 반환하지 않았다. 실제 HTTP 상태 및 서버 터미널을 확인하세요.'),
    'direct_http': ('Direct RAG HTTP 호출', 'RAG API가 HTTP 200을 반환하지 않았다. 실제 HTTP 상태 및 서버 터미널을 확인하세요.'),
    'invalid_http': ('입력 오류 회귀 검사', '잘못된 질문에 기대한 HTTP 422가 반환되지 않았다.'),
    'static_live': ('정적 파일 HTTP 검사', '현재 서버의 정적 파일이 HTTP 200이 아니거나 Fixture 서버의 응답이다.'),
    'server_ui_version_mismatch': ('정적 파일 버전 검사', '서버가 제공한 파일과 현재 프로젝트의 파일이 다르다. 다른 서버를 종료하고 재시작하세요.'),
    'paid_llm_opt_in_required': ('유료 호출 동의', '실제 LLM 호출이 필요한 실습이다. --allow-paid-llm 옵션을 명시하세요.'),
    'baseline_changed_use_fresh_project': ('DB 기준선 검사', '현재 DB와 저장된 기준선이 다르다. 변경 원인을 확인하고 강사 안내에 따라 새 기준 프로젝트를 사용하세요.'),
    'missing_db_baseline': ('DB 기준선 검사', 'outputs/db_before.json이 없다. 실습 01 Live 기준선 확인이 필요하다.'),
    'db_changed_or_external_update': ('DB 기준선 검사', '실습 전후 DB Snapshot이 다르다. 외부 사용자 변경 여부도 확인하세요.'),
    'duplicate_capture': ('브라우저 증거 검사', '서로 다른 테스트의 request_id가 중복되었다. 실제 요청을 각각 기록하세요.'),
    'capture_error_response': ('브라우저 증거 검사', '성공 응답 대신 서버 오류 JSON이 저장되었다. Network 상태와 서버 로그를 확인하세요.'),
    'capture_not_live_request_id': ('브라우저 증거 검사', '실제 요청 UUID 형식이 아니다. Fixture가 아닌 실제 API 응답을 저장하세요.'),
    'invalid_case': ('브라우저 증거 검사', '지원하지 않는 테스트 사례 ID이다.'),
    'missing_capture': ('브라우저 증거 검사', 'outputs/live/Txx.json이 없다. Network의 실제 API Response를 저장하세요.'),
    'missing_capture_record': ('브라우저 증거 검사', '응답 JSON 또는 meta.json이 없다. 실제 응답을 저장한 뒤 record_capture를 실행하세요.'),
    'capture_task_changed': ('브라우저 증거 검사', '기록한 테스트 ID/검색 조건이 현재 실행 조건과 다르다. 동일 조건에서 다시 요청하고 기록하세요.'),
    'capture_modified': ('브라우저 증거 검사', '응답 파일 또는 request_id가 기록 당시와 다르다. 실제 Network 응답을 다시 저장하고 기록하세요.'),
    'capture_ui_changed': ('브라우저 증거 검사', 'UI 또는 main.py가 기록 후 변경되었다. 서버 재시작 후 다시 요청하고 기록하세요.'),
    'internal_error': ('서버 내부 실행', '분류되지 않은 내부 오류이다. 서버 터미널의 예외 종류와 발생 위치를 확인하세요.'),
}


def reason_key(reason):
    # T01~T07 캡처 분류값에 한해 접미어를 허용한다.
    if not isinstance(reason, str):
        return None
    if reason in REASON_GUIDE:
        return reason
    key = re.sub(r'_T0[1-7]$', '', reason)
    return key if key in ('missing_capture', 'missing_capture_record', 'capture_task_changed', 'capture_modified', 'capture_ui_changed') else None


def safe_diagnostic(exc):
    """프로젝트 내부 파일·줄·함수, 예외 종류, 정해진 안내만 제공. 값/원문/locals/절대경로는 제외."""
    root = Path(__file__).resolve().parents[2]
    frames = []
    tb = exc.__traceback__
    while tb is not None:
        try:
            path = Path(tb.tb_frame.f_code.co_filename).resolve().relative_to(root)
            if path.parts and path.parts[0] in ('app', 'tools', 'tests') and path.suffix == '.py':
                frames.append({'file': path.as_posix(), 'line': tb.tb_lineno, 'function': tb.tb_frame.f_code.co_name})
        except (ValueError, OSError):
            pass
        tb = tb.tb_next
    info = {'exception_type': type(exc).__name__}
    if frames:
        # require()는 공통 검증 헬퍼이므로 실제 검사 위치를 우선 표시한다.
        checks = [f for f in frames if not (f['file'] == 'tools/common.py' and f['function'] in ('require', 'expect_http', 'raise_remote_error'))]
        info['location'] = (checks or frames)[-1]
        info['project_frames'] = frames[-8:]
    if isinstance(exc, ServiceError):
        key = reason_key(exc.reason)
        info['code'] = exc.code
        if key:
            info['reason'] = exc.reason
            info['stage'], info['hint'] = REASON_GUIDE[key]
        else:
            info['stage'] = '서비스 오류'
            info['hint'] = exc.message
    else:
        name = type(exc).__name__
        hints = {
            'ConnectError': '서버에 연결하지 못했습니다. 127.0.0.1:8000에서 python -m app.main이 실행 중인지 확인하세요.',
            'ReadTimeout': '서버 응답을 받는 중 시간 초과입니다. 서버 터미널과 --http-timeout 설정을 확인하세요.',
            'ConnectTimeout': '서버 연결 시간 초과입니다. 서버 실행 상태를 확인하세요.',
            'ValidationError': 'Pydantic 스키마의 필수 필드 및 자료형을 확인하세요.',
            'RequestValidationError': 'API 요청 필드와 자료형/길이 조건을 확인하세요.',
            'ResponseValidationError': '서버의 response_model 출력 계약을 확인하세요.',
            'JSONDecodeError': 'JSON 파일 또는 응답이 완전한 JSON 객체인지 확인하세요.',
            'FileNotFoundError': '필요한 파일과 현재 프로젝트 경로를 확인하세요.',
            'ModuleNotFoundError': '현재 Python 가상환경과 필수 패키지 설치 상태를 확인하세요.',
            'ImportError': '현재 SDK 버전 및 import 경로를 확인하세요.',
            'UnboundLocalError': '조건 분기 전에 지역 변수의 기본값을 초기화했는지 확인하세요.',
            'AttributeError': '객체의 속성/SDK API가 현재 코드와 호환되는지 확인하세요.',
            'NotImplementedError': '해당 실습 TODO 구현을 완료하세요.',
        }
        info['hint'] = hints.get(name, '표시된 파일과 함수의 실행 조건을 확인하세요. 원본 예외 내용은 보호합니다.')
    # from None으로 숨긴 원본 예외도 종류와 숫자 상태만 진단에 활용한다.
    cause = exc.__cause__ or exc.__context__
    if cause is not None and cause is not exc:
        info['cause_type'] = type(cause).__name__
        status = getattr(cause, 'status_code', None)
        if type(status) is int and 100 <= status <= 599:
            info['upstream_http_status'] = status
    # 입력값을 포함하는 ValidationError 문자열은 사용하지 않는다.
    validation = next((e for e in (exc, cause) if type(e).__name__ in ('ValidationError', 'RequestValidationError', 'ResponseValidationError')), None)
    if validation is not None:
        fields = {'body','response','query','path','question','category_code','status','answer','source_ids','sources','tool_trace','tool_results','validation','request_id','report_id','keyword','limit','k','latency_ms','tool','data','rows','row','source_id','revision','index_status','embedding_fresh','report_count','citations_match_context','required_tools_observed','tool_call_id','title','author','content','overview','details','page','page_size','keyword','active_version_no'}
        errors = validation.errors()
        info['validation_count'] = len(errors)
        info['validation_fields'] = [
            {'field': '.'.join(str(x) if type(x) is int or (isinstance(x,str) and x in fields) else '(field)' for x in e.get('loc', ())),
             'type': e.get('type') if e.get('type') in ('missing','extra_forbidden','string_type','string_too_short','string_too_long','int_type','int_parsing','bool_type','list_type','dict_type','literal_error','greater_than_equal','less_than_equal','json_invalid','model_type','float_type','value_error','union_tag_invalid','union_tag_not_found') else 'other_validation'}
            for e in errors[:8]
        ]
    if isinstance(exc, ServiceError) and exc.diagnostic:
        # 코드에서 정의한 안전한 요약만 기록한다. 모델 문자열, 입력값은 전달하지 않는다.
        info['observed'] = exc.diagnostic
    # HTTP 클라이언트가 확인한 실제 상태. 원격 코드 위치는 서버 로그에서 확인한다.
    if hasattr(exc, 'http_diagnostic'):
        info['http'] = exc.http_diagnostic
    return info


def log_request_error(request, exc, status):
    # 실제 입력 URL/쿼리 대신 라우트 템플릿만 기록한다. 원본 traceback을 출력하지 않는다.
    route = getattr(request.scope.get('route'), 'path', None) or '(unmatched)'
    logging.getLogger('uvicorn.error').warning(
        'D33 HTTP 오류 method=%s route=%s status=%s diagnostic=%s',
        request.method, route, status, safe_diagnostic(exc))

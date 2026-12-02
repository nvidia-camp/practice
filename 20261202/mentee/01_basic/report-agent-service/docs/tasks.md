# TODO 안내
기본필수: Python 3개, UI 연결 3개 (멘토는 완성본)

## 개념과 파일 연결
`app/main.py` → `app/api/reports.py` → `app/services/report_service.py` → `app/db/report_repository.py` → `Database.write()` → PostgreSQL.
기존 Agent의 Repository.read()는 계속 READ ONLY이다. reports 부모와 유형별 상세 행을 한 트랜잭션에 INSERT한다. 정상 종료=commit, 예외=rollback. `revision`을 사용하여 오래된 수정 요청을 거절한다. 보고서 유형은 등록 이후 변경하지 않는다. Prompt 유형은 활성 버전을 별도 테이블에 보존한다.

## 수행
1. Swagger /docs에서 API를 확인하고 `GET /api/v1/reports/schema-check`, `GET /api/v1/reports/summary`를 호출한다.
2. `app/services/report_steps.py`의 D33-B01(common_values), D33-B02(next_revision)를 완성한다. 응용/심화는 D33-A01(page_offset), 심화는 D33-H02(next_prompt_version)도 완성한다.
3. Fixture 테스트를 먼저 실행한다. 통과 후 Live 명령으로 실제 CRUD를 수행한다. Live 명령은 baseline을 저장한 뒤 이 실행에서 만든 보고서를 등록·조회·수정·삭제한다.
4. Swagger에서 직접 연습하려면 `docs/API_CONTRACT.md`의 JSON을 복사한다. 신규 ID·Revision을 기록하고 해당 ID만 수정/삭제한다. 기존 63번은 읽기 전용이다.

## 완료 조건
201 신규 등록, 200 목록/상세/수정, stale revision 409, 삭제 200 및 상세 GET 404를 확인한다. 부모/상세/연관 데이터 검사와 기존 데이터 hash 비교를 확인한다. 기존 ID는 수정하지 않는다. Fixture 결과와 실제 HTTP 결과를 분리한다.
## 개념과 파일 연결
`POST /reports/{id}/index` → `ReportService.index` → `ReportRepository.index_target` → `E5.encode_passage` → `store_vector`. 기존 검색은 `E5.encode(query)`의 `query:`를 사용하고, 저장 문서는 `passage:`를 사용한다. 기존 multilingual-e5-small 384차원 모델을 동일 Runtime에서 재사용한다.

## 수행
1. `report_steps.py`의 D33-B03(passage_text)를 구현한다. 응용/심화는 D33-A02(overview_digest)와 D33-A03(vector_literal), 심화는 D33-H01(same_document)도 구현한다.
2. 신규 등록 → `pending`, `embedding_fresh=false` → 인덱싱 → `ready`, `embedding_fresh=true` → 수정(Revision +1, pending) → 재인덱싱을 확인한다.
3. `FRESH` SQL의 모델명, vector_dims, vector_norm, indexed_revision, overview_hash를 읽고 왜 최신성 검사를 하는지 설명한다. GPU 실패 시 원본은 유지되며 이전에 정상인 벡터를 불필요하게 failed로 바꾸지 않는다.
4. 02 Live는 Chat LLM을 호출하지 않는다. 실제 CUDA E5로 개요를 벡터화하고 pgvector에 저장한다. `--allow-db-write`는 필요하다.

## 완료 조건
실제 신규/수정 데이터가 각각 revision=1/2로 변경되고 indexed_revision 및 hash와 일치할 때만 fresh=true이다. 테스트 종료 시 자동 생성한 보고서와 연관 행을 삭제한다.
## 수행
`app/static/index.html`은 화면, `styles.css`는 기본 배치, `app.js`는 동작이다. 이미 제공한 단순 UI shell을 활용한다. 멘티는 AI Tool을 사용하여 `app.js`의 **D33-UI-01 requestJSON**, **D33-UI-02 collectDraft** 두 함수를 완성한다. TODO/NotImplemented 자리 표시자를 제거하되 나머지 로직은 유지한다. `prompts/build.md` 참고.

1. `python -m tools.check_changes`로 보호 파일 확인.
2. server A 재시작 후 브라우저에서 보고서 목록/신규 등록/상세/수정/삭제/인덱싱 버튼을 확인한다. 쓰기는 자기 프로젝트 실습 데이터만. 페이지의 제목/유형 필터도 확인한다. **일단 작성한 보고서는 07에서 사용하고 정리해도 된다.**
3. F12 → Network: GET/POST/PUT/DELETE Method, URL, JSON Payload, HTTP Status, Response 확인. `source_id`·SQL·LLM key를 브라우저에서 생성하지 않는다.
4. 아래 자동 Live 명령은 정적 파일과 실제 목록 조회만 검사한다. 직접 화면에서 등록·수정·삭제의 성공/실패를 확인한다. `requestJSON`은 HTTP 오류와 JSON 오류·네트워크 오류를 구분하고 자동 재시도하지 않는다.

## 완료 조건
보고서 관리 화면에서 실제 저장 결과를 확인하고, 수정 시 pending/false 및 stale revision 충돌을 확인한다. 동일 Origin과 UI 표시를 직접 확인한다. 디자인 자체로 채점하지 않는다.
## 수행
멘티는 AI Tool로 `app.js`의 **D33-UI-03 askEndpoint**를 완성한다. `rag` → `/api/v1/rag/ask`, `agent` → `/api/v1/agent/ask`. 기존 `.text` 모델 응답 처리 및 strict Validator를 변경하지 않는다. Direct RAG 최대 300자, Agent 최대 1000자. 전체 Category는 null.

1. 실제 화면에서 Direct RAG(기존 적격 63번의 핵심 내용)와 Agent(유형별 등록 건수)를 각각 확인한다.
2. `sources`의 source_id와 본문 인용, `tool_trace.tool_call_id`와 `tool_results.tool_call_id`를 연결한다. Direct RAG는 Agent Trace가 없고 SQL 전용 결과는 sources=[]가 정상이다.
3. 0과 false, 근거 부족/미완료/HTTP 오류를 구분한다. DOM에는 textContent를 사용한다. 고정 Fixture의 경우 실제 LLM이 실행됐다고 주장하지 않는다.
4. 아래 Live 명령은 기존 데이터의 Direct RAG와 T05를 각각 실제 HTTP 호출한다. 브라우저에서 추가 질문을 실행할 때 유료 비용이 발생한다.

## 완료 조건
실제 응답의 업무 status, Sources, Trace, SQL Result 및 latency_ms가 화면에 올바르게 반영된다. 기존 모델의 비결정적 실패는 숨기지 않고 원인을 진단한다.

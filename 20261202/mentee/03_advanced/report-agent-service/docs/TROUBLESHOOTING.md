# 오류 진단
| 오류 | 확인할 곳 | 조치 |
|---|---|---|
| ConnectError | 테스트 진단 endpoint, 서버 A | python -m app.main 실행/8000 포트 확인 |
| wrong_server / change_scope | OpenAPI title·서버 파일·write_scope·보호 파일 | 다른 서버 종료, 현재 프로젝트 재시작; 해시를 임의 갱신하지 않는다 |
| DB_SCHEMA_MISMATCH | /reports/schema-check 및 서버 diagnostic.checks | 기존 ERD/실제 DB columns·FK·vector 확인; 자동 DDL 금지 |
| DB_UNAVAILABLE / report_write_failed | 서버 로그 SQLSTATE·오류 종류 | DB 권한/스키마/제약조건 확인; rollback 확인 |
| WRITE_SCOPE_DENIED | editable / marker | 자기 프로젝트 신규 실습 보고서만 변경 |
| REPORT_CONFLICT | revision, category_code | 다시 조회, 현재 revision 사용. 유형 변경 금지 |
| 422 | Network Body / Pydantic | 필수 공통/유형별 필드·날짜/시간대 확인 |
| EMBEDDING_UNAVAILABLE / index_not_fresh | E5, CUDA, passage prefix, hash/revision | 실제 값 확인. 원본 삭제 또는 벡터 임의 변경 금지 |
| invalid_model_json | Agent/Pipeline의 AIMessage.text, parse_answer | 모델 JSON 계약 확인. 기존 검사 제거 금지 |
| agent_citation | SQL/RAG 인용 규칙, validator의 inline/declared/allowed 수치 | Prompt 확인. SQL 출처 [] 및 RAG [RPT-ID] 일치 |
| rag_status_rule | RAG_PROMPT, 모델 status·출처 | 문서 내용에 대한 상태 판단만 수행하는지 확인 |
| validation_flags | 필수 Tool 및 실행 Trace | 필수 도구의 실제 호출/결과 확인 |
| NOT_IMPLEMENTED/ui_todo | report_steps.py 또는 app.js | 현재 단계의 TODO 완성. 서버 재시작 |
| db_outside_changed | db_before/after | 외부 동시 수정 또는 승인되지 않은 변경 확인. 기존 데이터 초기화 금지 |

로그의 code/reason, diagnostic.location(file/line/function), phase/endpoint/HTTP status를 읽는다. Server의 진단은 테스트 터미널과 다를 수 있다. DB URL, API key, 원문 응답을 게시하지 않는다. 자동 통과를 만들기 위해 테스트/Validator를 수정하지 않는다. 네트워크 응답 유실 시 신규 등록 결과를 목록에서 재확인한다. `*_cleanup_failure.json`에 생성 ID가 남으면 해당 실습 보고서만 UI에서 확인 후 삭제한다. `write_scope.txt`는 유지한다.

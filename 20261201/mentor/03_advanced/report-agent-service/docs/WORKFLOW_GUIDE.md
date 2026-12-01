# 현업 구현 흐름

1. 기존 API와 두 Tool 기준선 확인.
2. Tool input Schema 및 SDK 주입 ID 구분.
3. Repository의 고정 SQL과 Tool Factory 연결, 실제 PostgreSQL 검증.
4. 5개 Tool 등록 및 TaskSpec의 지원 업무 확인.
5. 선행 Tool 결과의 ID가 다음 Model 호출에서 사용되는지 검증.
6. Middleware와 요청별 Meter의 실행 상한 및 실패를 결정적 Fixture로 검증.
7. FastAPI Agent Endpoint 연결. Direct RAG 유지.
8. Postman/실제 HTTP/회귀 테스트.

TaskSpec은 제한된 정규식 기반 업무 정책이며 인증이나 권한 검증이 아니다. 등록한 다섯 Tool은 모두 모델에 제공되지만 RequestScope가 실제 실행을 제한한다. SQL 읽기 전용은 DB Role 권한과 별개이다. SQL Preview는 원문 전체가 아니며 외부 LLM에 전달될 수 있다. 강의실의 허가된 교육 데이터만 사용.

실제 정상 업무의 결과는 모델 선택에 의존한다. Tool을 선택하지 못하거나 허위 출처를 만들면 정상 완료가 아니다. API 응답의 tool_results는 SQL 결과이며 RAG sources와 구분한다.

실습 08은 7개 정상 Task + 부재 ID + Direct RAG의 유료 호출을 포함한다. 반복 비용이 발생하므로 실습 04~05에서 저장한 로그는 복습에 재사용하되 최종 HTTP 실행은 별도 검증한다. `--allow-paid-llm`는 실행기 보호 장치일 뿐 서버 자체의 비용 제한 기능은 아니다. Swagger/Postman에서 직접 요청하면 호출 비용이 발생할 수 있다.

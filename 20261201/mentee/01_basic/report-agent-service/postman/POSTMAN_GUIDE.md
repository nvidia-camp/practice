# 실제 HTTP 검증
1. Uvicorn 실행 후 Collection/Environment를 import하고 Day32 Local 선택.
2. report_id, keyword, missing_id는 실제 DB에서 확인한 값으로 지정. keyword는 따옴표·역슬래시 없는 문자열 사용.
3. Health 요청 실행.
4. 실제 모델 호출 비용을 이해한 경우 allow_paid_llm=true로 변경. Send 또는 Runner 실행.
5. HTTP 상태와 업무 상태, tool_trace, tool_results 확인. 실패 시 완료로 처리하지 않음.
6. Postman 검사는 응답 계약 위주이다. DB 독립 대조와 Snapshot은 tools.run_lab 08 --live --allow-paid-llm에서 수행.
API Key는 Postman에 넣지 않는다. Collection 실행은 실제 LLM 호출을 발생시킨다.

재검수: 중복 call ID·필수 Tool·조회 ID·결과 상태를 추가 대조합니다. Postman의 JavaScript 숫자 비교는 안전한 정수 범위의 실습 ID만 사용하세요. DB 독립 검증은 Python 실행기가 수행합니다.

파일명: `agent.postman_collection.json`, `local.postman_environment.json` (내용은 재검수본과 동일).

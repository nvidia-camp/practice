# 실습 01 완료 기준

- 파일: environment.json, report_check.json, db_before.json, baseline_day31.json
- 검사: 기존 Runtime Health와 실제 Day31 Direct RAG/두 Tool 복합 업무를 TestClient로 실행. 환경·DB 적격 ID 확인 후 실제 LLM 호출. 기존 서비스의 HTTP 계약을 비교하며 새 Day32 TODO는 호출하지 않는다.
- 주의: Health의 llm_live_verified=false는 모델 인증 성공을 보장하지 않는다. 실제 baseline 응답을 별도로 확인한다.

실제 데이터 수치·자연어 답변은 고정하지 않는다. Fixture mode와 live mode를 구분하고 skip/failed/incomplete를 완료로 인정하지 않는다.

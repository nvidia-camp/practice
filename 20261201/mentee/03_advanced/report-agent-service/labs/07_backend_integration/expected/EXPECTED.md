# 실습 07 완료 기준

- 파일: live_07_T05.json, lab_07_live.json
- 검사: Uvicorn 실제 HTTP로 /health, OpenAPI, Agent 집계 200·completed 및 DB 결과 확인. 별도 Fixture에서 422·500·Runtime DI 검사.
- 주의: Agent API와 Direct RAG API를 유지한다. 실제 서버가 이전 Day31이면 OpenAPI title 검사로 거절된다.

실제 데이터 수치·자연어 답변은 고정하지 않는다. Fixture mode와 live mode를 구분하고 skip/failed/incomplete를 완료로 인정하지 않는다.

## 재검수 추가
`outputs/live_07_direct_rag.json`에 실제 Direct RAG 응답을 별도 저장하고 출처/보고서 ID를 검사합니다. Stage 07에서 두 API를 모두 확인합니다. RAG 생성 1회 추가 비용이 발생할 수 있습니다.

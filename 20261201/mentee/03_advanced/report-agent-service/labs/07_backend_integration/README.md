# 실습 07 — Backend Integration

프로젝트 루트에서 실행. 앞 단계 TODO를 완료하세요.

## 구현 위치
- D32-A07-01 · `app/api/agent.py`: Agent Service에 현재 요청과 Meter를 전달하세요.
- D32-A07-02 · `app/api/agent.py`: 검증된 Agent 결과를 반환하세요.
- D32-A07-03 · `app/api/agent.py`: 요청별 독립 Meter를 생성하세요.
- D32-A07-04 · `app/api/agent.py`: 실제 처리 전 사용자 ID 범위를 검사하세요.

## 실행
```bash
python -m tools.run_lab 07 --live --allow-paid-llm
```
서버 별도 터미널에서 `python -m app.main` 실행 후 요청하세요.
실제 실행에 실패하면 정상 완료로 기록하지 않습니다. Fixture 검사와 Live 실행은 별개입니다. `--report-id`, `--keyword`, `--missing-id`로 실제 DB에 맞게 조정합니다.

## 강의 대응
44페이지 · 20분.

## 실행 결과 확인
`outputs/live_07_T05.json, lab_07_live.json`

Uvicorn 실제 HTTP로 /health, OpenAPI, Agent 집계 200·completed 및 DB 결과 확인. 별도 Fixture에서 422·500·Runtime DI 검사.

## 현업 포인트
Agent API와 Direct RAG API를 유지한다. 실제 서버가 이전 Day31이면 OpenAPI title 검사로 거절된다.

## 재검수 추가
`outputs/live_07_direct_rag.json`에 실제 Direct RAG 응답을 별도 저장하고 출처/보고서 ID를 검사합니다. Stage 07에서 두 API를 모두 확인합니다. RAG 생성 1회 추가 비용이 발생할 수 있습니다.

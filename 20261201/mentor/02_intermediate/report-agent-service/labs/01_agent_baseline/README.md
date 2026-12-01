# 실습 01 — 기존 Agent 확인

프로젝트 루트에서 실행. 앞 단계 TODO를 완료하세요.

## 구현 위치
- 환경 및 기존 비교 서비스 확인 (TODO 없음)

## 실행
```bash
python -m tools.run_lab 01 --live --allow-paid-llm
```
실제 실행에 실패하면 정상 완료로 기록하지 않습니다. Fixture 검사와 Live 실행은 별개입니다. `--report-id`, `--keyword`, `--missing-id`로 실제 DB에 맞게 조정합니다.

## 강의 대응
7페이지 · 10분.

## 실행 결과 확인
`outputs/environment.json, report_check.json, db_before.json, baseline_day31.json`

기존 Runtime Health와 실제 Day31 Direct RAG/두 Tool 복합 업무를 TestClient로 실행. 환경·DB 적격 ID 확인 후 실제 LLM 호출. 기존 서비스의 HTTP 계약을 비교하며 새 Day32 TODO는 호출하지 않는다.

## 현업 포인트
Health의 llm_live_verified=false는 모델 인증 성공을 보장하지 않는다. 실제 baseline 응답을 별도로 확인한다.

# 실습 08 — Agent Verification

프로젝트 루트에서 실행. 앞 단계 TODO를 완료하세요.

## 구현 위치
- D32-B08-01 · `tools/verify.py`: HTTP 200과 별도로 업무 완료 상태를 검사하세요.
- D32-B08-02 · `tools/verify.py`: 필요한 Tool 실행을 검사하세요.

## 실행
```bash
python -m tools.run_lab 08 --live --allow-paid-llm
```
서버 별도 터미널에서 `python -m app.main` 실행 후 요청하세요.
실제 실행에 실패하면 정상 완료로 기록하지 않습니다. Fixture 검사와 Live 실행은 별개입니다. `--report-id`, `--keyword`, `--missing-id`로 실제 DB에 맞게 조정합니다.

08번은 01번에서 저장한 `outputs/db_before.json`을 기준으로 사용합니다. 요청을 보내기 전에 현재 DB가 그 기준과 일치하는지 확인하고, 실행 후 `outputs/db_after.json`도 같은 기준과 비교합니다. 인덱싱을 초기 준비 단계에서 수행했다면, 이를 완료한 DB로 01번부터 새 실습을 시작하세요.

## 강의 대응
50페이지 · 15분.

## 실행 결과 확인
`outputs/live_08_T01~T08.json, db_after.json, lab_08_live.json`

7개 정상 Task, 존재하지 않는 ID의 insufficient_evidence, 잘못된 질문의 422, Direct RAG 회귀 및 DB Snapshot 일치. API와 구조화 결과를 직접 대조.

## 현업 포인트
정확한 자연어 답변 문장은 고정하지 않는다. Citation 일치는 사실성 보증이 아니다. 외부 DB 변경이 없을 때 Snapshot 비교가 유효하다. 실패 결과는 개별 파일과 단계 failed로 기록된다.

## 재검수 추가
중복 SQL result ID, 거짓 validation flag, 실제 집계값과 답변의 불일치도 검사합니다. Day31 RAG Service와 LCEL 회귀 테스트를 포함합니다.

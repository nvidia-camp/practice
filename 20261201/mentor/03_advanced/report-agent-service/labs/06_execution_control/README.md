# 실습 06 — Execution Control

프로젝트 루트에서 실행. 앞 단계 TODO를 완료하세요.

## 구현 위치
- D32-A06-01 · `tools/verify.py`: Tool 호출 예약 수와 상한을 비교하세요.
- D32-A06-02 · `tools/verify.py`: Model 호출 예약 수와 상한을 비교하세요.
- D32-A06-03 · `tools/verify.py`: 사용량 보고 수와 Model 예약 수를 비교하세요.
- D32-A06-04 · `tools/verify.py`: 경과 시간의 유효성을 검사하세요.

## 실행
```bash
python -m tools.run_lab 06
```
실제 실행에 실패하면 정상 완료로 기록하지 않습니다. Fixture 검사와 Live 실행은 별개입니다. `--report-id`, `--keyword`, `--missing-id`로 실제 DB에 맞게 조정합니다.

## 강의 대응
38페이지 · 15분.

## 실행 결과 확인
`outputs/lab_06_fixture.json`

결정적 Meter 테스트에서 상한 도달 후 추가 예약 거절, fatal 이후 신규 Model 예약 거절, 병렬 예약 상한 준수.

## 현업 포인트
호출 예약 수는 성공 API 횟수와 다르다. Middleware와 Meter는 전체 HTTP Deadline이나 이미 실행 중인 작업 취소를 보장하지 않는다.

## 재검수 추가
SDK ScriptedModel에서 Model/Tool 상한과 잘못된 인수·Timeout(504)을 재현합니다. HTTP Timeout 응답 테스트는 별도 Stub에서 수행합니다.

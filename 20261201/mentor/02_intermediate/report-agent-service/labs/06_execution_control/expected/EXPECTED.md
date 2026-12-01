# 실습 06 완료 기준

- 파일: lab_06_fixture.json
- 검사: 결정적 Meter 테스트에서 상한 도달 후 추가 예약 거절, fatal 이후 신규 Model 예약 거절, 병렬 예약 상한 준수.
- 주의: 호출 예약 수는 성공 API 횟수와 다르다. Middleware와 Meter는 전체 HTTP Deadline이나 이미 실행 중인 작업 취소를 보장하지 않는다.

실제 데이터 수치·자연어 답변은 고정하지 않는다. Fixture mode와 live mode를 구분하고 skip/failed/incomplete를 완료로 인정하지 않는다.

## 재검수 추가
SDK ScriptedModel에서 Model/Tool 상한과 잘못된 인수·Timeout(504)을 재현합니다. HTTP Timeout 응답 테스트는 별도 Stub에서 수행합니다.

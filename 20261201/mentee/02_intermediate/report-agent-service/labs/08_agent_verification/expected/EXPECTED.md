# 실습 08 완료 기준

- 파일: live_08_T01~T08.json, db_after.json, lab_08_live.json
- 검사: 7개 정상 Task, 존재하지 않는 ID의 insufficient_evidence, 잘못된 질문의 422, Direct RAG 회귀 및 DB Snapshot 일치. API와 구조화 결과를 직접 대조.
- 주의: 정확한 자연어 답변 문장은 고정하지 않는다. Citation 일치는 사실성 보증이 아니다. 외부 DB 변경이 없을 때 Snapshot 비교가 유효하다. 실패 결과는 개별 파일과 단계 failed로 기록된다.

실제 데이터 수치·자연어 답변은 고정하지 않는다. Fixture mode와 live mode를 구분하고 skip/failed/incomplete를 완료로 인정하지 않는다.

## 재검수 추가
중복 SQL result ID, 거짓 validation flag, 실제 집계값과 답변의 불일치도 검사합니다. Day31 RAG Service와 LCEL 회귀 테스트를 포함합니다.

# 실습 05 완료 기준

- 파일: live_05_T06.json, live_05_T07.json, lab_05_live.json
- 검사: T06 제목 첫 ID와 후속 상세 ID 일치; T07 rag_search + lookup_status 모두 found. T07의 순서는 고정하지 않는다.
- 주의: Scope는 선행 ToolMessage와 Ledger가 다음 Model 호출에 반영된 뒤 ID를 허용한다. HTTP Trace 순서만으로 모델 라운드를 증명할 수 없고 서버 Validator가 별도 검사한다.

실제 데이터 수치·자연어 답변은 고정하지 않는다. Fixture mode와 live mode를 구분하고 skip/failed/incomplete를 완료로 인정하지 않는다.

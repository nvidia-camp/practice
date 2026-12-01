# 실습 04 완료 기준

- 파일: live_04_T05.json, lab_04_live.json
- 검사: 등록된 5개 Tool 중 집계 업무에 필요한 count_reports_by_category가 실제 호출되어 completed. 집계 수치·tool_results·trace를 비교.
- 주의: 모델이 호출을 선택하지 않으면 성공으로 만들지 않는다. 5개 등록 확인은 SDK fixture 테스트에서 검증한다.

실제 데이터 수치·자연어 답변은 고정하지 않는다. Fixture mode와 live mode를 구분하고 skip/failed/incomplete를 완료로 인정하지 않는다.

## 재검수 추가
`outputs/registered_tool_schemas.json`에 실제 Factory의 공개 Schema를 저장합니다. SDK ScriptedModel 테스트가 실제 5개 등록을 확인합니다. 실제 단일 업무는 집계 1건, 나머지 단일 업무는 08에서 확인합니다.

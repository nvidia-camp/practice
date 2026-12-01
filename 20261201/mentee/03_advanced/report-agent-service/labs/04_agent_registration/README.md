# 실습 04 — 5개 Tool 등록

프로젝트 루트에서 실행. 앞 단계 TODO를 완료하세요.

## 구현 위치
- D32-A04-01 · `app/agent.py`: 제목 검색 Tool Factory를 등록하세요.
- D32-A04-02 · `app/agent.py`: 상세 조회 Tool Factory를 등록하세요.
- D32-A04-03 · `app/agent.py`: 집계 Tool Factory를 등록하세요.
- D32-A04-04 · `app/agent.py`: 현재 요청의 Scope를 생성하세요.

## 실행
```bash
python -m tools.run_lab 04 --live --allow-paid-llm
```
실제 실행에 실패하면 정상 완료로 기록하지 않습니다. Fixture 검사와 Live 실행은 별개입니다. `--report-id`, `--keyword`, `--missing-id`로 실제 DB에 맞게 조정합니다.

## 강의 대응
26페이지 · 15분.

## 실행 결과 확인
`outputs/live_04_T05.json, lab_04_live.json`

등록된 5개 Tool 중 집계 업무에 필요한 count_reports_by_category가 실제 호출되어 completed. 집계 수치·tool_results·trace를 비교.

## 현업 포인트
모델이 호출을 선택하지 않으면 성공으로 만들지 않는다. 5개 등록 확인은 SDK fixture 테스트에서 검증한다.

## 재검수 추가
`outputs/registered_tool_schemas.json`에 실제 Factory의 공개 Schema를 저장합니다. SDK ScriptedModel 테스트가 실제 5개 등록을 확인합니다. 실제 단일 업무는 집계 1건, 나머지 단일 업무는 08에서 확인합니다.

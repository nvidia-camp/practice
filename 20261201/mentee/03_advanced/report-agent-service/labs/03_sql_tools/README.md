# 실습 03 — 신규 SQL Tool

프로젝트 루트에서 실행. 앞 단계 TODO를 완료하세요.

## 구현 위치
- D32-A03-01 · `app/tools/title_tool.py`: 제목 검색의 조회 상한을 전달하세요.
- D32-A03-02 · `app/tools/detail_tool.py`: 상세 조회 ID를 전달하세요.
- D32-A03-03 · `app/tools/count_tool.py`: API Category를 집계 함수에 전달하세요.
- D32-A03-04 · `app/db/repository.py`: 제목 SQL의 Category bind parameter를 연결하세요.
- D32-A03-05 · `app/db/repository.py`: 상세 SQL의 Category bind parameter를 연결하세요.

## 실행
```bash
python -m tools.run_lab 03 --live
```
실제 실행에 실패하면 정상 완료로 기록하지 않습니다. Fixture 검사와 Live 실행은 별개입니다. `--report-id`, `--keyword`, `--missing-id`로 실제 DB에 맞게 조정합니다.

## 강의 대응
20페이지 · 20분.

## 실행 결과 확인
`outputs/lab_03_live.json`

실제 PostgreSQL 읽기 전용 조회 3개와 SDK ToolCall 결과·Ledger를 대조. 제목은 ID 오름차순 최대 5건, 상세는 최대 3000자, 집계는 6개 Category(0 포함).

## 현업 포인트
SQL Tool 자체는 GPU 추론과 LLM 호출을 하지 않는다. 실제 검증은 같은 DB에서 별도 SELECT를 수행한다. 데이터가 동시에 수정되면 비교 실패할 수 있다.

## 재검수 추가
실제 SQL Tool 8개 사례(기본 3개 + Category별 3개 + `%_` literal 검색 + 부재 ID 상세)를 DB의 독립 SELECT와 대조합니다. 실제 0건 Category가 없으면 0건은 Fixture로 검증합니다. DB Snapshot 비교는 실습 08에서 수행합니다.

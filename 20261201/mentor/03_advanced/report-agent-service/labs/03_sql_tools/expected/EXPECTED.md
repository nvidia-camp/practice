# 실습 03 완료 기준

- 파일: lab_03_live.json
- 검사: 실제 PostgreSQL 읽기 전용 조회 3개와 SDK ToolCall 결과·Ledger를 대조. 제목은 ID 오름차순 최대 5건, 상세는 최대 3000자, 집계는 6개 Category(0 포함).
- 주의: SQL Tool 자체는 GPU 추론과 LLM 호출을 하지 않는다. 실제 검증은 같은 DB에서 별도 SELECT를 수행한다. 데이터가 동시에 수정되면 비교 실패할 수 있다.

실제 데이터 수치·자연어 답변은 고정하지 않는다. Fixture mode와 live mode를 구분하고 skip/failed/incomplete를 완료로 인정하지 않는다.

## 재검수 추가
실제 SQL Tool 8개 사례(기본 3개 + Category별 3개 + `%_` literal 검색 + 부재 ID 상세)를 DB의 독립 SELECT와 대조합니다. 실제 0건 Category가 없으면 0건은 Fixture로 검증합니다. DB Snapshot 비교는 실습 08에서 수행합니다.

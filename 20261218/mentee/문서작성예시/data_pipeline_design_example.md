# 데이터 Pipeline 설계서 (Data Pipeline Design)

- 문서 버전: v0.1 (수업 예시)
- 작성 시점: ETL 구현·배포 전 · 스키마/실행 방식 변경 시
- 작성 목적: 추출·변환·검증·적재의 의존 관계와 재실행 정책을 설계합니다.
- 예시 상태: 설계 예시
- 대상: Iris → PostgreSQL
- 권장 저장 위치: reports/data_pipeline_design.md

| 항목 | 작성 예시 |
| --- | --- |
| 입력 / 대상 | 검증된 Iris 가공 CSV → PostgreSQL iris_measurements |
| 흐름 | Extract → Transform/Validation → Load → 적재 건수 확인 |
| 적재 키 | (dataset_version, sample_id) 복합 고유키; 같은 버전 재실행 시 중복 방지 |
| 실행 방식 | 수동 Batch → 필요 시 스케줄링; 실행 ID별 기록 |
| 오류 대응 | 부적합 분리, 트랜잭션 실패 시 롤백, 원인 수정 후 동일 버전 재실행 |
| 출력 | 테이블·적재 이력·검증 결과·학습용 Export |

## 비고
문서 검색용 pgvector 적재는 문서 Chunk/Embedding 별도 Pipeline으로 설계합니다. 이 예시는 정형 데이터 RDB 적재 설계입니다.

# 데이터셋 인수인계서 (Dataset Handover)

- 문서 버전: v0.1 (수업 예시)
- 작성 시점: 품질 검증·적재 결과 확인 후 · AI 개발 담당자에게 전달
- 작성 목적: 데이터 사용자가 경로·스키마·제약·재현 방법을 이해하고 인수하도록 합니다.
- 예시 상태: 전달 준비 예시 · 인수 전
- 대상: Iris 학습용 데이터 전달
- 권장 저장 위치: reports/dataset_handover.md

| 항목 | 작성 예시 |
| --- | --- |
| 전달 대상 | AI Engineer · iris_measurements |
| 전달 위치 | data/processed/iris_measurements.csv (예정) / DB 테이블 (적재 확인 후) |
| 동봉 문서 | 데이터 사전, 품질관리 계획서/검증보고서, 데이터셋 명세서, 적재 결과·변경이력 |
| 사용 방법 | 측정값 4개 Feature, species Target; sample_id는 학습 입력에서 제외 |
| 유의사항 | 분할 후 Scaling, 중복/누수 검토, 원천 출처 보존 |
| 인수 조건 | 실제 파일·해시·DB 결과 및 품질 검토 확인 후 인수 |

## 비고
아직 후속 ETL·학습용 데이터 인수인계는 수행하지 않았습니다.

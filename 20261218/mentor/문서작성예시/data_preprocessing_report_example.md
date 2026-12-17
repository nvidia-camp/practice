# 데이터 전처리 결과보고서 (Data Preprocessing Report)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/data_preprocessing_report.md`

**12/21 검토용 표는 13,611행을 유지했고 별도 분류용 CSV는 13,543행으로 구성했다.**

| 구분 | 작성 내용 |
|---|---|
| 입력 | 원본 XLSX 13,611행 × 17열 |
| 전처리 | sample_id를 추가하고 16개 양수형 특성과 Class를 확인했다. 누락 0개, 격리 0행이다. |
| 중복 목록 | HOROZ 68쌍을 확인했다. 첫 쌍은 본문 5,505번과 5,506번이며 Excel에서는 5,506행과 5,507행이다. |
| 검토용 결과 | 원본의 13,611행을 모두 보관했다. 6교시와 8교시의 값 비교를 통과했다. |
| 분류용 사본 | 68쌍의 뒤쪽 행을 각각 제외했다. HOROZ는 1,928행에서 1,860행으로 줄었고 나머지 6개 품종의 수는 같다. |
| 판정 | 전처리 산출물은 review_required다. 모델 확인에는 공개 원본에서 별도 구성한 CSV를 사용했다. |

[제외 후보 68쌍](../운영/Dry_Bean/duplicate_pairs.csv) · [품종별 비교](../운영/Dry_Bean/class_counts.csv)

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)

# 데이터셋 명세서 (Dataset Specification / Data Card)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/dataset_specification.md`

**측정값 16개로 품종을 예측하는 다중 분류 실습에 사용한다.**

| 구분 | 작성 내용 |
|---|---|
| 이름·버전 | Dry Bean · UCI 602 · 2020 · 배포 파일 3,043,341바이트 |
| 구성 | 통합 문서 1개, 관측 시트 1개와 인용 안내 시트 1개. 본문 13,611행, 원본 17열 |
| 품종별 원본 수량 | BARBUNYA 1,322 · BOMBAY 522 · CALI 1,630 · DERMASON 3,546 · HOROZ 1,928 · SEKER 2,027 · SIRA 2,636 |
| 학습용 사본 | 13,543행. 훈련 8,125행, 검증 2,709행, 시험 2,709행이다. 품종 비율을 반영해 분할 시드 42를 사용했다. |
| 활용 범위 | 기준 모델과 DNN 비교, 품종별 오분류 분석. 사진 자체는 제공하지 않는다. |
| 제약 | 최다 품종과 최소 품종의 수가 다르다. 전체 정확도와 품종별 지표를 함께 확인한다. |

[분할 건수](../운영/Dry_Bean/class_counts.csv) · [CPU 검증 기록](../운영/Dry_Bean/experiments.csv)에서 학습 조건과 검증 결과를 대조한다.

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)

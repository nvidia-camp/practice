# 데이터셋 인수인계서 (Dataset Handover)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/dataset_handover.md`

**12/21 담당자에게 12/18 원본과 검수 근거를 전달한다. 13,611행 중 삭제한 행은 없다.**

| 구분 | 작성 내용 |
|---|---|
| 보내는 역할 / 받는 역할 | 데이터 수집 담당 → 정형 전처리 담당 → AI 모델 담당 |
| 원천 파일 | `semester_02_datasets/01_structured/excel/dry_bean/Dry_Bean_Dataset.xlsx` |
| 작업 사본 | `data/raw/files/Dry_Bean_Dataset.xlsx` |
| 동봉 근거 | 원본 출처와 이용 조건, 데이터 카탈로그, 2교시 inspection.json, 데이터 사전, 품질검증 결과 |
| 인수 검사 | 파일 크기 3,043,341바이트, SHA-256 대조, 13,611행 × 17열, 7품종, 빈 셀 0개 |
| 검토 요청 | HOROZ 68쌍의 동일값을 검토한다. 원본 행 번호와 작업 표본 번호의 차이는 1이다. |
| 다음 수업 | 12/21 정형 검토와 12/23 매핑에 원본 전체를 사용한다. 12/28에는 검토를 거친 분류용 사본으로 별도 학습한다. |

[원본 인수 방법](../../semester_02_datasets/Dry_Bean_연계안내.md) · [카탈로그 작성 예시](dataset_catalog_example.md)

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)

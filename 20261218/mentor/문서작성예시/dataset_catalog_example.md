# 데이터 카탈로그 (Dataset Catalog)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/dataset_catalog.csv`

**같은 원천을 다시 찾고 파일 내용의 일치 여부를 확인할 수 있도록 등록했다.**

| 구분 | 작성 내용 |
|---|---|
| dataset_id / format | dry_bean / xlsx |
| source_url | https://archive.ics.uci.edu/dataset/602/dry+bean+dataset |
| license / version | CC BY 4.0 / UCI-602-2020 |
| acquired_at | 2026-12-16T02:08:56+00:00 |
| 공통 경로 | `01_structured/excel/dry_bean/Dry_Bean_Dataset.xlsx` |
| 작업 경로 | `data/raw/files/Dry_Bean_Dataset.xlsx` |
| bytes / status | 3,043,341 / original_distribution |
| sha256 | `a9efa69741c6c5d95167c962a13da23a456f7e940402a5add12639790e01f714` |
| label_source | KOKLU & OZKAN의 원본 Class 열 |
| known_issues | 동일한 측정값과 품종이 발견된 HOROZ 68쌍을 보존했다. 별도 관측인지 검토가 필요하다. |

[공통 카탈로그](../../semester_02_datasets/metadata/dataset_catalog.csv)에는 배포 경로를, [개인 카탈로그 예시](../01_basic/reports/dataset_catalog.csv)에는 실제 작업 경로를 기재했다.

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)

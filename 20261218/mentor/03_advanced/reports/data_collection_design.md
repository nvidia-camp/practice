# 데이터 수집 설계서 (Data Collection Design)

- 문서 버전: v0.1 (수업 예시)
- 작성 시점: 계획서 확정 후 · Collector 구현 전
- 작성 목적: 수집 코드의 책임, 입력·출력 및 실패 처리 방식을 정합니다.
- 예시 상태: 설계 예시
- 대상: USGS + Web 수집 Pipeline
- 권장 저장 위치: reports/data_collection_design.md

| 항목 | 작성 예시 |
| --- | --- |
| 입력 | URL·PARAMS / 승인 HTML 및 .source.json |
| 모듈 | collector.py: collect_api(run_dir) / run_collection.py: Web·실행 통합 |
| 저장 | 05_collection_pipeline/outputs/collection_*/raw/ · 원천은 덮어쓰지 않음 |
| 검증 / 실패 | HTTP·features 구조·출처·해시 검사 / success·empty·failed 구분 |
| 출력 | preview.csv, extracted.json, collection_manifest.json |

## 비고
39~44페이지의 코드 설계와 대응합니다. 오늘은 계획서에 구현·저장 방식을 포함해 간단히 작성해도 됩니다.

## Dry Bean · 2교시 추가 검토

| 구분 | 작성 내용 |
|---|---|
| 입력 | `semester_02_datasets/01_structured/excel/dry_bean/Dry_Bean_Dataset.xlsx` |
| 원천 선택 | `sample("dry_bean")`이 출처 목록에서 파일을 찾고 SHA-256을 검사한다. |
| 저장 | `copy_sample`이 작업 폴더에 원본 바이트를 복사한다. 이미 있는 사본은 해시가 일치할 때만 재사용한다. |
| 읽기 | `read_only=True`로 행을 순서대로 읽고 `Dry_Beans_Dataset`만 선택한다. 첫 행은 열 이름으로 보관한다. |
| 집계 | 16개 측정값과 Class를 한 묶음으로 세어 품종별 수량 및 동일값 후보를 기록한다. |
| 오류 대응 | 열 수나 마지막 열 이름이 다르면 실행을 중단한다. 원본의 버전과 시트 선택부터 확인한다. |
| 출력 | `02_data_exploration/outputs/inspect_…/inspection.json`의 `dry_bean` 항목 |

[전체 예시](../../문서작성예시/data_collection_design_example.md)

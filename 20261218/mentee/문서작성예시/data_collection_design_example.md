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
| 저장 | outputs/collection_*/raw/ · 원천은 덮어쓰지 않음 |
| 검증 / 실패 | HTTP·features 구조·출처·해시 검사 / success·empty·failed 구분 |
| 출력 | preview.csv, extracted.json, collection_manifest.json |

## 비고
39~44페이지의 코드 설계와 대응합니다. 오늘은 계획서에 구현·저장 방식을 포함해 간단히 작성해도 됩니다.

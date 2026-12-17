# 데이터 수집 결과보고서 (Data Collection Report)
- 문서 버전 v5 · 5교시 오프라인 실행 결과
- 검증 환경 Windows · Python 3.13.16
- 실행 일시(UTC) 2026-12-16T08:07:10.469302+00:00
- 실행 명령: `python 05_collection_pipeline/run_collection.py --mode offline`
- Run ID: `collection_cwmirvs4`
- 원천 및 증빙: `expected/collection_cwmirvs4/collection_manifest.json` (실제 실행본 보존)
- 계획서: `reports/data_collection_plan.md`

## 1. 수행 결과
| 대상 | 실행 방식 | 계획 | 실제 건수 | 상태 | 증빙 |
|---|---|---|---|---|---|
| 날씨 예보 | offline | 24 시간행 목표 | 미확인(미실행) | not_run | OfflineNoRequest |
| 지진 관측 | offline | 최대 10개 | 미확인(미실행) | not_run | OfflineNoRequest |
| HTML | provided_file | 제목 1개, 최대 5링크 | 1 | success | raw/web_raw.html |
| Iris | provided_file | 150행 | 150 | success | raw/iris.csv |

## 2. 품질 및 무결성
- Iris: 150행 × 5열, 필수 값 결측 0개, 동일 값의 초과 중복 후보 1행. 동일 개체인지는 확인하지 않았으므로 임의 제거하지 않음.
- HTML: 실제 제공 nginx 배포 파일, 제목 1개와 링크 2개 추출. 외부 USGS 페이지 방문 결과 아님.
- Iris SHA-256: `f13ffa8fdd56fd8e6c8d16d4081a3fbd3114bcd0aae4256c43205169cd9d1449`
- HTML SHA-256: `fb47468a2cd3953c7131431991afcc6a2703f14640520102eea0a685a7e8d6de`
- `verify_outputs.py`: 구조·원천 해시 검사 PASS. API 수집 성공을 의미하지 않음.

## 3. 문제점 및 조치
- 이번 검수에서는 오프라인 모드로 실행해 날씨·지진 API를 호출하지 않았습니다. 두 소스는 `not_run`이며 수집량 0으로 기록하지 않음. 전체 상태 **partial**.
- 강사 PC에서 이용조건 검토 후 실제 API 1회 호출 및 `prepare_snapshots.py` 실행. Snapshot이 확보되면 원천 취득 시각·파라미터·해시와 함께 재검증.
- 별도 단위 테스트는 Mock으로 실행했으며 테스트 수치/응답을 본 결과에 포함하지 않음.

## 4. 후속 전달
- Iris 원천과 nginx HTML, 실제 Manifest 및 카탈로그를 전처리 담당자에게 전달 가능. Iris 중복 처리 기준은 12/21 품질관리 계획서에서 확정.
- ECG·임상 CT·전체 동물 데이터 및 API 원천은 별도 확보/승인 필요. 검토 완료 전 학습 또는 외부 재배포하지 않음.

## Dry Bean · 2교시 추가 검토

| 구분 | 작성 내용 |
|---|---|
| 실행 범위 | 12/18 실습 2교시 · 제공 원천 검사 · 외부 네트워크 요청 0회 |
| 실행 명령 | `python 02_data_exploration/02_data_source.py` |
| 계획 대비 | 원본 1/1개, 데이터 13,611/13,611행, 17/17열 확인. 통합 문서의 시트 2개 중 데이터 시트는 1개다. |
| 완전성 | 측정값 16열과 정답 1열에서 빈 셀 0개. 품종 7개를 확인했다. |
| 특이사항 | 같은 값 68쌍, 검토 후보 136행, 한 행씩 남길 때의 초과분 68행. 수집에서 삭제한 행은 0개다. |
| 5교시 별도 기록 | 오프라인으로 HTML 1건·Iris 150행 확인. 날씨와 지진은 미호출로 not_run, 전체 partial이다. 원천 검사와 API 건수를 합산하지 않는다. |
| 후속 조치 | 12/21에 원본 해시를 다시 확인하고 동일값 행의 처리 기준을 기록한다. |

[전체 예시](../../문서작성예시/collection_report_example.md)

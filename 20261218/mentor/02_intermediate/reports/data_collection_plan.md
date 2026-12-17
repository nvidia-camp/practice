# 데이터 수집 계획서 (Data Collection Plan)
- 문서 버전: v1.0 · 강사용 작성 예시
- 작성 시점: 수집 전
- 작성 목적: 기상 및 지진 관측 정보를 원천 상태로 확보하고, HTML/CSV의 구조와 수집 이력을 다음 데이터 전처리 실습에 전달한다.

| 대상 | 수집 조건 | 목표/범위 | 출력 |
|---|---|---|---|
| Open-Meteo | 37.5665, 126.9780; hourly temperature_2m,precipitation; forecast_days=1; Asia/Seoul | 시간별 24행 목표 (예보값) | weather_raw.json |
| USGS | 2014-01-01~02 UTC; minmagnitude=4; limit=10; time-asc | 최대 10개 관측 사건, 실제 응답 수 기준 | api_raw.json |
| HTML | nginx 제공 파일; 승인된 USGS 브라우저 저장본은 선택 | 제목 및 최대 5링크; 출처 확인 | web_raw.html, extracted.json |
| Iris | 제공 scikit-learn 배포 CSV, 원본 150행 | 150행 × 5열 | iris.csv |

- 실제 코드 설정: common/config.py SPECS. API 호출은 이용조건 확인 후 --mode live, 실패 시 실제 snapshot만 사용. 미확보 상태는 not_run/failed로 기록.
- 저장 방식: 원천은 data/raw/ 및 05_collection_pipeline/outputs/collection_*/raw/, 파생은 별도 preview 또는 extracted.json. 실행별 새 폴더, 원본 덮어쓰기 금지.
- 직접 조사 후보: NYC 311 (https://data.cityofnewyork.us/d/erm2-nwe9). 이후 접수 시각·민원 유형·담당기관 분석에 활용. 주소 및 개인정보 수집 제외. 아직 확보 여부는 별도 기록.

## 최소 품질관리 계획
| 품질 항목 | 기준 |
|---|---|
| 완전성 | weather 세 hourly 배열 존재·동일 길이; USGS features 및 사건 id·properties·geometry 존재; Iris 필수 5열 |
| 유효성 | JSON Content-Type, 배열 타입, 온도 °C/강수 mm, timezone Asia/Seoul, GeoJSON lon/lat/depth |
| 수량 | weather 24행 목표, USGS 10개는 상한, 204는 0건 정상; Iris 150행 |
| 무결성 | 원천 SHA-256 일치, 기존 원천 보존 |
| 오류 대응 | 실패/미실행 분리, 실제 건수 모를 때 null, Snapshot 캡처 시각 보존, 후속 작업 전 품질검사 |

## 수집 설계
소스별 fetch/parse → 05_collection_pipeline/collector.py → 05_collection_pipeline/run_collection.py → Manifest + catalog_evidence.csv → 결과보고서. 실제 API 네트워크 실행은 강사 PC에서 사전 점검한다.

## Dry Bean · 2교시 추가 검토

| 구분 | 작성 내용 |
|---|---|
| 수집 목적 | 12/28에 Wine으로 익힌 다중 분류 과정을 표본이 더 많은 정형 데이터에 적용한다. |
| 수집 대상 | UCI Dry Bean 원본 XLSX 1개, 관측값 13,611행, 측정값 16개, 품종 7개 |
| 확보 방법 | 강사가 2026-12-16 11시 08분 56초(KST)에 확보한 공개 배포본을 공통 폴더에서 복사한다. 수강생은 다시 다운로드하지 않는다. |
| 범위 | Dry_Beans_Dataset 시트의 2~13,612행을 읽는다. Citation_Request는 통합 문서에 그대로 보존한다. |
| 보관 위치 | `data/raw/files/Dry_Bean_Dataset.xlsx`와 이번 `inspection.json`을 보관한다. |
| 인수 기준 | 3,043,341바이트, 원본과 같은 SHA-256, 17열, 필수 항목 결측 0개. 같은 값의 행은 목록으로 검토한다. |
| 실패 조치 | 해시가 다르면 해당 사본의 사용을 멈추고 공통 원천을 다시 검사한다. 기존 사본은 분리해 둔다. |

[전체 예시](../../문서작성예시/data_collection_plan_example.md)

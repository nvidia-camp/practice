# Day 01 · Advanced · 수강생용

Git Bash에서 이 난이도 폴더를 기준으로 실행합니다. [기본 설치 안내](../README.md) · [선택 API 설정 안내](03_api_collection/README.md)

2026년 12월 18일 금요일　|　필수 18개 · 선택 7개

과제 번호를 검색하고 BEGIN과 END 사이의 `raise NotImplementedError(...)` 한 줄을 지우세요. 같은 들여쓰기로 필요한 코드를 작성합니다. 두 경계 주석은 남기고 저장하세요.

## 진행 순서

모든 명령은 현재 난이도 `03_advanced` 폴더에서 실행합니다. 공통 데이터의 위치를 유지하세요. 같은 단계의 앞 교시 결과만 사용하며 다른 난이도 폴더는 필요하지 않습니다.

```bash
python check.py --list
```

| 교시 | 내용 | 필수 | 선택 |
|---|---|---|---|
| 1 | [데이터 분석과 통계](01_statistics/README.md) | 20261218-A-01-01 · 20261218-A-01-02 · 20261218-A-01-03 | 없음 |
| 2 | [원천 탐색과 수집 계획](02_data_exploration/README.md) | 20261218-A-02-01 · 20261218-A-02-02 · 20261218-A-02-03 | 20261218-A-02-04 · 20261218-A-02-05 |
| 3 | [공개 API 요청과 응답 검증](03_api_collection/README.md) | 20261218-A-03-01 · 20261218-A-03-02 · 20261218-A-03-03 · 20261218-A-03-04 · 20261218-A-03-05 | 20261218-A-03-06 · 20261218-A-03-07 · 20261218-A-03-08 |
| 4 | [HTML 원천과 링크 추출](04_web_collection/README.md) | 20261218-A-04-01 · 20261218-A-04-02 · 20261218-A-04-03 | 20261218-A-04-04 · 20261218-A-04-05 |
| 5 | [수집 통합과 결과 검증](05_collection_pipeline/README.md) | 20261218-A-05-01 · 20261218-A-05-02 · 20261218-A-05-03 · 20261218-A-05-04 | 없음 |

필수 번호를 먼저 마치고 `python check.py 교시번호`로 검사합니다. 번호 없이 실행하면 필수만, `--all`을 붙이면 선택까지 모두 검사합니다. 검사에는 외부 접속이 필요 없습니다. 검사 후 실제 실습 명령을 실행하여 본인의 결과를 남기세요.

**심화 공통 모듈**　3교시는 `common/utils/http_policy.py`의 20261218-A-03-01부터 시작합니다. 5교시는 `common/utils/validation.py`의 20261218-A-05-04까지 완료하세요. 날씨와 지진은 `03_api_collection/03_weather.py`와 `03_api_collection/03_api_collection.py`, 웹은 `04_web_collection/04_web_scraping.py`에서 처리합니다.

## 1교시 · 데이터 분석과 통계

강의 6~24쪽 · 총 90분 중 Python 실습과 보고 15분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-A-01-01 | `01_statistics/01_statistics.py` | 유효 건수 기준으로 통계량과 초과율 계산하기 |
| 필수 | 20261218-A-01-02 | `01_statistics/01_statistics.py` | 측정값과 기준을 독립적으로 변경하기 |
| 필수 | 20261218-A-01-03 | `01_statistics/01_statistics.py` | 이항분포로 단측 검정의 p값 계산하기 |

[1교시 안내](01_statistics/README.md)를 열고 응답 시간 예시에서 300 ms를 **초과**한 요청을 집계합니다. 응답 시간이 기준과 같은 요청은 초과 건수에서 제외합니다. 측정값과 기준을 동시에 바꾸지 말고 매번 원래 자료에서 다시 시작합니다.

```bash
python check.py 1
python 01_statistics/01_statistics.py
```

`01_statistics/outputs/statistics.json`을 읽고 [분석 보고서](reports/statistics_report.md)에 분모, 단위와 해석을 기록하세요. 9건 중 1건, 2건, 3건이 늦을 때 목표 초과 여부에 대한 근거가 어떻게 달라지나요? 단측 검정 결과와 표본의 한계를 함께 쓰세요.

2교시부터는 [설치 안내](../README.md)에 따라 기본 패키지를 설치하고 공통 원천을 점검하세요.

## 2교시 · 원천 탐색과 수집 계획

강의 25~37쪽 · 실습 20분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-A-02-01 | `02_data_exploration/02_data_source.py` | Iris 측정값을 표로 읽기 |
| 필수 | 20261218-A-02-02 | `02_data_exploration/02_data_source.py` | GeoJSON에서 지리 객체 목록 반환하기 |
| 필수 | 20261218-A-02-03 | `02_data_exploration/02_data_source.py` | 이미지 크기와 중앙 픽셀 기록하기 |
| 선택 | 20261218-A-02-04 | `02_data_exploration/inspect_extra.py` | Excel 시트 목록과 XML 루트 확인하기 |
| 선택 | 20261218-A-02-05 | `02_data_exploration/inspect_extra.py` | 원천별 크기와 해시를 카탈로그에 기록하기 |

### 필수 실행

위 필수 구간을 저장한 뒤 동작을 먼저 검사하세요.

```bash
python check.py 2
```

계획서와 출처 검토서를 연 뒤 수집 목적과 원천별 이용 조건을 기록합니다. Iris, 도시 지점 GeoJSON, 고양이 사진과 Dry Bean 통합 문서의 구조를 확인합니다.

```bash
python 02_data_exploration/02_data_source.py
```

**추가 원천 확인**　같은 명령이 Dry Bean도 읽습니다. `dry_bean`에서 `rows`, `feature_count`, `class_counts`의 품종 수를 확인하고 `reports/dataset_catalog.csv`의 `dry_bean` 행에 원본 출처, 작업 복사본 경로, 바이트 수, SHA-256과 중복 검토 결과를 기록하세요. `data/raw/files/Dry_Bean_Dataset.xlsx`를 12/21까지 보관합니다. `Citation_Request`는 인용 안내이므로 건수에서 제외합니다.

`02_data_exploration/outputs/inspect_*/inspection.json`에서 Iris 150행·5열, 지리 객체 58건, 사진 451×300과 3채널을 확인합니다. GeoJSON은 도시 좌표 예시입니다. 3교시 지진 관측 파일과 구별하세요. `reports/data_collection_plan.md`의 계획과 `common/config.py`의 설정이 일치해야 합니다. 공식 URL이 있는 추가 데이터 후보 1개를 조사하고 `reports/source_review.md`와 `reports/dataset_catalog.csv`에 기록하세요.

### 선택 실습과 제공 예제

```bash
python check.py 2 --extra
```

기본 실행과 별도입니다. Excel·XML·신호를 확인하려는 경우에만 실행합니다.

```bash
python 02_data_exploration/inspect_extra.py
```

`02_data_exploration/outputs/catalog_*/`의 extra_inspection.json과 catalog_evidence.csv를 비교합니다.

## 3교시 · 공개 API 요청과 응답 검증

**Git Bash · 필수 실습은 설정 없이 진행합니다.** `.env`가 없거나 네 줄이 모두 비어 있어도 지진·날씨 과제와 모의 검사를 진행할 수 있습니다. [선택 API 발급과 설정 방법](03_api_collection/README.md)을 확인하세요.

강의 38~47쪽 · 실습 30분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-A-03-01 | `common/utils/http_policy.py` | 일시적인 응답만 재시도 대상으로 구분하기 |
| 필수 | 20261218-A-03-02 | `03_api_collection/03_api_collection.py` | 지진 요청을 공통 재시도 함수에 맡기기 |
| 필수 | 20261218-A-03-03 | `03_api_collection/03_api_collection.py` | 지진 이벤트 목록을 다음 반복문에 연결하기 |
| 필수 | 20261218-A-03-04 | `03_api_collection/03_weather.py` | 날씨 요청을 공통 재시도 함수에 맡기기 |
| 필수 | 20261218-A-03-05 | `03_api_collection/03_weather.py` | 같은 시각의 기온과 강수량 배열 준비하기 |
| 선택 | 20261218-A-03-06 | `03_api_collection/03_geocoding.py` | 도시 검색 결과를 네 열로 정리하기 |
| 선택 | 20261218-A-03-07 | `03_api_collection/03_pagination.py` | 페이지별 조회 조건을 독립적으로 만들기 |
| 선택 | 20261218-A-03-08 | `03_api_collection/03_pagination.py` | 페이지 경계에서 중복된 미리보기 행 제거하기 |

**공통 폴더**　20261218-A-03-01을 먼저 작성하세요. 날씨와 지진이 같은 재시도 함수를 사용합니다.

### 필수 실행

위 필수 구간을 저장한 뒤 동작을 먼저 검사하세요.

```bash
python check.py 3
```

먼저 위의 모의 검사를 마친 뒤 아래에서 **한 가지 모드만** 고릅니다. 5교시 reuse는 소스별로 가장 최근의 개별 실행을 읽습니다. 실제 수집 후 offline을 실행하면 최신 포인터가 미실행 기록을 가리킵니다. 기존 원천 파일은 보존됩니다.

**live**　출처·사용 조건과 조직의 접근 허용 범위를 확인한 경우에만 각각 한 번 실행하세요.

```bash
python 03_api_collection/03_weather.py --mode live
python 03_api_collection/03_api_collection.py --mode live
```

**snapshot**　강사가 제공한 실제 캡처와 해당 메타데이터가 있을 때만 실행하세요. 기본 ZIP에는 API 캡처가 없습니다.

```bash
python 03_api_collection/03_weather.py --mode snapshot
python 03_api_collection/03_api_collection.py --mode snapshot
```

**offline**　외부 접속과 실제 캡처를 모두 쓸 수 없을 때 미실행 기록을 남깁니다.

```bash
python 03_api_collection/03_weather.py --mode offline
python 03_api_collection/03_api_collection.py --mode offline
```

서울 하루 예보는 24개 시간행이 목표입니다. 지진 조회는 2014년 1월 1~2일 UTC 구간에서 규모 4 이상, 최대 10건입니다. HTTP 204의 건수는 0, 실패와 미실행의 건수는 미확인입니다.

`data/raw/api/`의 개별 실행 폴더에서 collection_record.json을 확인하세요. HTTP 200 응답은 raw 아래 weather_raw.json 또는 api_raw.json으로 저장됩니다. `03_api_collection/outputs/individual/`에 최신 기록을 가리키는 파일이 생깁니다.

개별 요청으로 정상 해석한 JSON은 미리보기 CSV도 생성합니다. 정상 응답을 확보했다면 `python 03_api_collection/preview_csv.py weather` 또는 `python 03_api_collection/preview_csv.py usgs`로 미리보기를 따로 만들 수 있습니다.

### 선택 실습과 제공 예제

```bash
python check.py 3 --extra
```

아래 선택 명령은 해당 출처에 대한 이용 조건을 확인한 뒤에만 실행합니다.

- `python 03_api_collection/03_geocoding.py --mode live` : 도시명으로 좌표 조회 (1회).
- `python 03_api_collection/03_pagination.py --mode live` : 공개 조회에서 `SOCRATA_APP_TOKEN`은 선택입니다. NYC 311 최대 2페이지, 원천 페이지와 결합 CSV 분리. 외부 접근이 안 되면 `--mode offline`로 미실행 기록.
- SEC 기업 공시 선택 실습은 `SEC_CONTACT_EMAIL`을 설정한 뒤 `python 03_api_collection/03_sec.py --mode live`로 실행하세요. 재공시로 기간별 값이 중복될 수 있습니다.
- NAVER 지역 검색 선택 실습은 같은 앱에서 발급한 `NAVER_CLIENT_ID`와 `NAVER_CLIENT_SECRET`을 설정한 뒤 `python 03_api_collection/optional/03_naver_local.py`로 실행하세요. 이 수업에서는 조회만 합니다.

## 4교시 · HTML 원천과 링크 추출

강의 48~57쪽 · 실습 30분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-A-04-01 | `04_web_collection/04_web_scraping.py` | 본문에서 첫 번째 제목 요소 찾기 |
| 필수 | 20261218-A-04-02 | `04_web_collection/04_web_scraping.py` | 주소가 있는 링크를 문서 순서대로 추출하기 |
| 필수 | 20261218-A-04-03 | `04_web_collection/04_web_scraping.py` | 상대 링크와 문서 요약 필드 추가하기 |
| 선택 | 20261218-A-04-04 | `04_web_collection/download_file.py` | 파일 응답을 받아 ZIP 검사에 넘기기 |
| 선택 | 20261218-A-04-05 | `04_web_collection/fetch_allowed_html.py` | 웹 수집 후보의 주소를 정규화하기 |

### 필수 실행

위 필수 구간을 저장한 뒤 동작을 먼저 검사하세요.

```bash
python check.py 4
```

```bash
python 04_web_collection/04_web_scraping.py
```

제공된 nginx 기본 HTML은 실제 배포 파일입니다. USGS 웹 응답은 아니며 로컬 HTML Parsing 실습에 사용합니다. `04_web_collection/outputs/web_*/raw/web_raw.html`과 `extracted.json`을 비교합니다. 브라우저로 접근이 허용된 경우 강사가 검토한 실제 USGS 페이지를 브라우저에서 HTML 파일로 저장한 후, 실제 저장 시각을 입력하여 등록합니다.
```bash
python 04_web_collection/register_html.py "C:/workspace/usgs_api_docs.html" --acquired-at "실제 ISO8601 시각(+09:00)" --approved
python 04_web_collection/04_web_scraping.py --html usgs
```

등록 전에 reports/source_review.md의 승인/권리 조건을 작성합니다. 자동 방문은 허용 여부가 확인된 경우에만 합니다.

제공 파일의 첫 제목은 Welcome to nginx!이고 링크는 2개입니다. 등록한 개인 파일은 `python 04_web_collection/04_web_scraping.py --html own --html-id 실제ID`로 처리합니다.

### 선택 실습과 제공 예제

```bash
python check.py 4 --extra
```

파일 요청과 후보 주소 처리는 선택 과제입니다. 먼저 모의 검사로 확인하세요.

이용 조건·접근 허용 범위와 조직 정책을 강사와 확인한 경우에만 다음 명령을 실행하세요. 파일 수집과 웹 방문 없이도 기본 실습을 끝낼 수 있습니다.

- `python 04_web_collection/download_file.py --approved` : 출처 검토 후 UCI ZIP 원본 수집. 기존 제공 Iris CSV와 구분.
- `python 04_web_collection/fetch_allowed_html.py --approved --pages 1` : 강사가 USGS 약관/robots/허용 URL을 직접 검토한 경우에만. 심화는 `--pages 2`까지. 서버 정책이 불명확하거나 제한되면 중단.

## 5교시 · 수집 통합과 결과 검증

강의 58~66쪽 · 실습 35분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-A-05-01 | `05_collection_pipeline/collector.py` | 소스별 요청과 해석 함수를 공통 수집기에 연결하기 |
| 필수 | 20261218-A-05-02 | `05_collection_pipeline/run_collection.py` | 날씨와 지진의 처리 기록을 차례로 누적하기 |
| 필수 | 20261218-A-05-03 | `05_collection_pipeline/run_collection.py` | 수집 기록을 실행별 Manifest로 저장하기 |
| 필수 | 20261218-A-05-04 | `common/utils/validation.py` | 원천 파일 내용과 기록된 SHA-256 비교하기 |

**공통 폴더**　20261218-A-05-01~20261218-A-05-03에 이어 20261218-A-05-04도 작성합니다. 실행 후 integrity_checks.json에서 소스별 무결성을 확인합니다.

### 필수 실행

5교시 검사는 재사용하는 3·4교시 필수 구간도 함께 점검합니다.

```bash
python check.py 5
```

```bash
python 05_collection_pipeline/run_collection.py --mode reuse
python 05_collection_pipeline/verify_outputs.py
```

`reuse`는 앞서 실행한 개별 API 원천을 SHA-256 검증 후 재사용하므로 불필요한 재요청이 없습니다. `--mode live`는 새 요청, `--mode snapshot`은 강사가 실제로 확보한 Snapshot, `--mode offline`은 외부 요청 없이 HTML/Iris를 검사합니다. 승인된 USGS HTML은 `--html usgs`로 선택합니다.
`05_collection_pipeline/outputs/collection_*/collection_manifest.json`, `run_summary.json`, `catalog_evidence.csv`에서 실제 상태와 경로를 확인합니다. 부분 성공은 partial로 남깁니다. `verify_outputs.py` PASS는 파일 구조/무결성 통과이지 외부 API 수집 성공을 의미하지 않습니다.

`python check.py 5`는 새 요청 경로도 모의로 검사합니다. 실제 reuse에서는 3교시 기록을 사용합니다. 앞 두 소스가 not_run이고 웹과 Iris만 success이면 전체 상태는 partial입니다. 실제 데이터와 실패 원인을 `reports/collection_report.md`와 카탈로그에 기록하세요. 마지막에 `python check.py`로 다섯 교시를 점검하세요.

직접 확보한 원천과 HTML을 선택하려면 `python 05_collection_pipeline/run_collection.py --mode reuse --dataset-id 실제파일ID --html own --html-id 실제HTML_ID`를 사용합니다. ID는 등록한 값으로 바꾸세요.

## 제출 문서 5종

1. `reports/data_collection_plan.md`에서 수집 대상과 품질 기준을 정합니다.
2. `reports/source_review.md`에 이용 조건과 출처를 기록합니다.
3. `reports/dataset_catalog.csv`에 실제 경로·해시·상태를 갱신합니다.
4. `reports/collection_report.md`에 실행 ID, 실제 건수, 실패와 조치를 기록합니다.
5. `reports/statistics_report.md`에 1교시의 측정값, 계산 기준과 해석을 기록합니다.

데이터 품질 계획서와 수집 설계서는 선택·후속 문서입니다.

## 검사 방법

명령은 난이도 폴더에서 실행합니다. `tests` 폴더에서 열었다면 먼저 `cd ..`로 이동합니다.

| 명령 | 범위 |
|---|---|
| `python check.py --list` | 작성 위치와 미완성 번호를 확인합니다. 동작은 별도 검사합니다. |
| `python check.py 1` | 1교시 통계 실습을 검사합니다. 2~5교시도 해당 숫자를 입력합니다. 5교시는 3·4교시 필수 구간도 확인합니다. |
| `python check.py` | 다섯 교시의 필수 구간과 회귀 테스트를 실행합니다. |
| `python check.py --all` | 선택을 포함한 모든 구간과 테스트를 확인합니다. |
| `python -m unittest discover -s tests -v` | 개별 테스트 이름을 표시합니다. 미작성 필수는 실패하고 미완성 선택 검사 일부는 보류합니다. |

검사에는 제공된 공통 데이터와 모의 응답을 사용합니다. 실제 외부 요청은 보내지 않습니다. 모의 응답을 수집 실적으로 보고하지 마세요. 오류가 나면 번호, 파일, 입력, 반환값 순서로 확인하세요.

`python check.py --extra`는 선택 실습만 검사합니다. `python check.py 2 --extra`처럼 교시 번호를 붙이면 해당 교시의 선택만 검사합니다.

## 선택 데이터 시각화
배포 예제는 `python 02_data_exploration/view_data.py signal`로 확인합니다. 마지막 인자를 `phantom`, `sc`, `video`, `excel`, `pdf`로 바꿔 각 파일을 확인하세요. 별도 설치 예제는 `diabetes`, `eeg`, `mri`, `dicom`으로 실행하며 결과를 제출하지 않습니다. 선택 패키지는 `python -m pip install -r ../requirements_optional.txt`로 설치합니다.

## 직접 확보 데이터 사용 (공통 데이터 대체 가능)
1. 공식 출처·이용조건·수집 시각을 확인하여 `reports/source_review.md`와 수집 계획서에 기록합니다. 개인 식별 정보/비밀값은 포함하지 않습니다.
2. `python 02_data_exploration/register_data.py --help`로 등록 방법을 확인합니다. 실제 파일 경로, 고유 ID, 공식 URL, 이용조건, 실제 취득 시각(시간대 포함), `--approved`를 지정합니다. Windows의 공백이 있는 경로는 큰따옴표로 감쌉니다.
   등록 명령 형식(아래 대문자 값은 실제 정보로 바꿉니다):
   ```bash
   python 02_data_exploration/register_data.py "C:/workspace/MY_DATA.csv" --id my_csv --source-url "OFFICIAL_URL" --license "REVIEWED_TERMS" --acquired-at "ACTUAL_ISO8601_TIMESTAMP" --approved
   ```
3. CSV는 기본 UTF-8(또는 BOM), 쉼표, 첫 행 헤더입니다. 필요하면 `--encoding cp949`, `--delimiter ";"`, `--no-header`를 지정합니다. JSON 배열이 중첩되면 `--records-key data.items`처럼 배열 경로를 지정합니다. 확장자와 형식이 다른 경우 `--format`을 명시합니다.
4. `python 02_data_exploration/02_data_source.py --own my_csv my_json my_image`처럼 **실제로 등록한 ID**를 지정합니다. 등록된 ID만 실행하면 강사 제공 파일을 읽지 않습니다. 한 개 ID만 선택해도 됩니다. 수강생은 먼저 핵심 TODO를 완성하고 직접 확보 데이터로 확장합니다.
5. 직접 저장한 HTML도 같은 등록 도구로 `--id my_html --format html`을 지정한 뒤 `python 04_web_collection/04_web_scraping.py --html own --html-id my_html` 실행. 자동 방문하지 않으며 공식 출처 URL을 기준으로 상대 링크를 해석합니다.
6. `python 05_collection_pipeline/run_collection.py --mode reuse --dataset-id my_csv --html own --html-id my_html`로 자신이 확보한 파일·HTML을 선택합니다. `--mode offline`이면 API는 미실행으로 기록됩니다. 실제 등록된 ID로 바꾸세요. API의 요청 조건은 `common/config.py`에서 변경하며 계획서와 일치시킵니다.
7. 원천은 `data/raw/own/<ID>/original.*`와 `source.json`에 보존합니다. 같은 ID 재등록은 금지됩니다. 카탈로그에는 출처·파일 위치·해시·형식·검증 상태를 기록합니다.

CSV/JSON/이미지/XLSX/XML/HTML은 구조를 해석합니다. PDF·DICOM·신호·동영상·압축 파일은 이 등록 도구에서 원천/파일 정보만 검사(파일 단위 count)하며 자세한 디코딩·품질관리는 후속 수업 범위입니다. 기존 `view_data.py`는 배포본과 설치 패키지의 선택 예제를 구분합니다. `inspection_scope`, `count_unit`을 확인하고 파일 수와 행 수를 혼동하지 않습니다. 단일 JSON 객체는 records-key가 없으면 파일 1개로 기록됩니다. 공통 데이터셋은 읽기 전용 참조이며 원천이 실제로 없는 경우 등록된 파일로 대체합니다.

### 12/21에 넘길 파일 구분

이번 파이프라인은 날씨·지진·HTML·Iris 네 출처를 검증합니다. Dry Bean은 2교시에 확인한 원본과 `inspection.json`을 별도로 보관합니다. 수집 결과보고서에서도 두 검증 범위를 구분하고 5교시 Manifest에 Dry Bean을 임의로 추가하지 마세요.

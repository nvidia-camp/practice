# Advanced · 강사용

교시 폴더에서 Git Bash를 열었다면 `cd ..`로 `03_advanced`에 먼저 이동하세요. 아래 명령은 모두 난이도 폴더 기준입니다.

번호를 검색하면 정답과 구현 이유, 주요 인자, 확인할 결과가 나옵니다. BEGIN과 END 안이 수강생이 작성할 부분입니다.

## 3교시 · 공개 API 요청과 응답 검증

**Git Bash · 필수 실습은 설정 없이 진행합니다.** `.env`가 없거나 네 줄이 모두 비어 있어도 지진·날씨 과제와 모의 검사를 진행할 수 있습니다. 이 문서 아래에 선택 API별 발급 방법이 있습니다.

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

### 강사 확인 포인트

쿼리와 요청 헤더의 용도를 구분합니다. 204, 접속 실패, 미실행에서 기록할 건수가 각각 왜 다른지 질문합니다.

[전체 순서와 제출 문서](../README.md)

## 선택 API 설정과 발급 방법

**지진과 날씨만 실습한다면 여기서 설정할 값은 0개입니다.** 네 칸이 모두 비어 있거나 `.env` 파일이 없어도 됩니다. 기본 패키지를 설치하고 3교시 필수 문항을 작성한 뒤 난이도 폴더의 Git Bash에서 `python check.py 3`를 실행하세요. 외부 접속 없이 모의 응답으로 검사합니다. 실제 자료 수집은 해당 교시의 실행 안내를 따르세요.

| 하고 싶은 실습 | 준비할 값 | 비워 두면 |
|---|---|---|
| USGS 지진 · Open-Meteo 날씨 · 좌표 조회 | 없음 | 그대로 진행합니다. 실시간 요청은 통신과 서비스 상태에 따라 실패할 수 있습니다. |
| NAVER 지역 검색 | 같은 앱의 `NAVER_CLIENT_ID`와 `NAVER_CLIENT_SECRET` | 두 값 중 하나라도 없으면 해당 요청만 중단합니다. |
| NYC 311 페이지 조회 · 응용과 심화 | 필요할 때 `SOCRATA_APP_TOKEN` | 공개 SODA 2.x 요청에서 토큰 헤더를 생략합니다. 접속이 제한될 수 있습니다. |
| SEC EDGAR 기업 공시 | `SEC_CONTACT_EMAIL`에 연락 가능한 이메일 한 개 | 실시간 SEC 조회만 중단합니다. |

### 1. Git Bash에서 선택한 난이도 확인하기

VS Code에서 터미널 옆의 화살표를 눌러 **Git Bash**를 엽니다. 이미 `01_basic`, `02_intermediate`, `03_advanced` 중 한 곳에 들어왔다면 그대로 진행하세요. `mentee` 또는 `mentor` 폴더에 있다면 선택한 난이도로 한 번만 이동합니다. Basic은 `cd 01_basic`입니다.

```bash
pwd
ls -a
python -c "import sys; print(sys.executable)"
python check_env.py
```

`ls -a` 결과에 `.env.example`과 `check_env.py`가 있어야 합니다. Python 실행 경로가 VS Code에서 선택한 가상환경과 같은지 확인하세요. `dotenv`를 찾지 못하면 **현재 난이도 폴더에서** `python -m pip install -r ../requirements.txt`로 기본 패키지를 설치하세요.

### 2. 필요한 서비스가 있을 때만 .env 만들기

```bash
python check_env.py --init
```

위 명령은 `.env`가 없을 때만 예시를 복사합니다. 이미 있으면 기존 값을 보존합니다. VS Code 탐색기에서 **방금 선택한 난이도의 `.env`**를 열고 필요한 줄의 등호 오른쪽만 채우세요. `.env.example`은 배포용 빈 양식으로 남깁니다. 파일은 UTF-8로 저장합니다. `.env.txt`로 저장하면 읽지 못합니다.

```dotenv
NAVER_CLIENT_ID=
NAVER_CLIENT_SECRET=
SOCRATA_APP_TOKEN=
SEC_CONTACT_EMAIL=
```

이 네 줄은 파일의 내용입니다. 터미널에 붙여 넣지 마세요. 아래 세 서비스에서 사용할 항목만 골라 설정하세요. 값을 바꾼 뒤에는 파일을 저장하고 해당 파이썬 명령을 다시 실행합니다.

### 3. NAVER 지역 검색용 두 값 발급하기

1. [네이버 개발자 센터](https://developers.naver.com/)에 본인 계정으로 로그인합니다. **Application → 애플리케이션 등록**을 엽니다. 기존 앱에서 검색 API를 사용한다면 4단계로 이동하세요.
2. 최초 등록 시 약관과 계정 정보 등록 화면을 확인합니다. 안내에 따라 휴대폰 인증과 필요한 정보를 입력합니다.
3. 앱 이름은 예를 들어 `Day01지역검색`으로 정합니다. **사용 API → 검색**을 선택합니다. 지역 검색은 비로그인 방식입니다. **비로그인 오픈 API 서비스 환경**에서 실제 서비스 환경을 선택하고 요구하는 정보를 입력한 뒤 등록합니다. WEB 설정을 쓰는 경우 본인이 사용할 수 있는 서비스 URL을 입력합니다. 등록할 환경이 없으면 이 선택 실습을 건너뛰고 아래 좌표 조회로 진행하세요.
4. **Application → 내 애플리케이션 → 방금 등록한 앱 → 개요**로 이동합니다. Client ID를 복사하고 Client Secret 옆의 **보기**를 눌러 값을 확인합니다. 같은 앱의 두 값이 한 쌍입니다. 네이버 로그인 비밀번호를 입력하지 마세요.
5. 아래 예시의 등호 오른쪽을 각각 발급값으로 교체합니다. 따옴표나 꺾쇠를 추가하지 않습니다.

```dotenv
NAVER_CLIENT_ID=YOUR_CLIENT_ID
NAVER_CLIENT_SECRET=YOUR_CLIENT_SECRET
```

```bash
python check_env.py
python 03_api_collection/optional/03_naver_local.py
```

두 항목이 모두 입력됐는지 확인한 다음 한 번만 조회합니다. 성공하면 반환 건수와 검색 결과가 터미널에 표시됩니다. 이 수업에서는 결과를 파일·화면 캡처·학습 데이터로 남기지 않습니다. 키가 없다면 `python 03_api_collection/03_geocoding.py --mode live`로 도시명과 좌표의 관계를 확인할 수 있습니다. 좌표 조회는 업체 검색과 결과가 다릅니다.

[등록과 키 확인](https://developers.naver.com/docs/common/openapiguide/appregister.md) · [지역 검색 API](https://developers.naver.com/docs/serviceapi/search/local/local.md) · [이용약관](https://developers.naver.com/products/terms/)

### 4. NYC 311용 Socrata App Token 발급하기

**응용과 심화 전용입니다.** Basic에는 페이지 조회 파일이 없습니다. 이 실습의 SODA 2.x 공개 조회는 우선 토큰을 비워 둘 수 있습니다. 해당 서비스의 접속 조건이나 요청 한도에 따라 준비하세요.

1. [NYC Open Data](https://data.cityofnewyork.us/)에 접속해 **Sign In**을 선택합니다. 계정이 없으면 가입 화면에서 계정을 만들고 안내에 따라 이메일 인증 등을 마칩니다.
2. 로그인한 계정 메뉴의 **Developer Settings**로 이동합니다. 메뉴가 보이지 않으면 프로필 설정에서 찾습니다.
3. **App Tokens → Create New App Token**을 선택합니다. Name에는 `Day01 NYC311`, Description에는 `Read public NYC 311 records for a class exercise`처럼 실제 사용 목적을 작성하고 생성합니다.
4. 발급 목록에서 **App Token** 값을 복사합니다. 이 실습에서 `API Key`나 `App Secret`은 입력하지 않습니다. 아래 예시를 본인 토큰으로 교체합니다.

```dotenv
SOCRATA_APP_TOKEN=YOUR_APP_TOKEN
```

```bash
python check_env.py
python 03_api_collection/03_pagination.py --mode live
```

페이지 조회 선택 문항을 완성한 다음 실행합니다. 코드가 토큰이 있을 때만 `X-App-Token` 헤더를 붙입니다. 최대 두 페이지를 요청합니다. 401·403·429가 발생하면 요청을 멈추고 권한·버전·제한을 확인하세요. 외부 접속을 하지 않을 때는 `--mode offline`을 사용합니다. SODA 3의 인증 및 페이지 규칙은 별도로 확인합니다.

[공식 발급 화면 안내](https://support.socrata.com/hc/en-us/articles/210138558-Generating-App-Tokens-and-API-Keys) · [App Token과 요청 제한](https://dev.socrata.com/docs/app-tokens) · [API 버전](https://dev.socrata.com/docs/endpoints.html)

### 5. SEC 기업 공시 조회용 이메일 설정하기

1. EDGAR 공개 기업 재무 데이터 조회에는 별도의 키 발급이나 계정 가입이 필요 없습니다.
2. 본인이 연락을 받을 수 있고 외부 전송이 허용된 이메일을 선택합니다. 아래 주소는 설명용입니다. 실제 조회에는 반드시 본인 연락처를 입력하세요. 이름·전화번호·비밀번호는 쓰지 마세요.
3. 요청 시 `User-Agent`에 이 이메일이 포함되어 미국 SEC 서버로 전달됩니다. 이메일 전송을 원하지 않으면 이 실습을 건너뛰세요.

```dotenv
SEC_CONTACT_EMAIL=student@example.org
```

```bash
python check_env.py
python 03_api_collection/03_sec.py --mode live
```

팀별로 순서를 정해 한 번씩 실행합니다. 성공하면 기업 공시 응답과 실행 기록을 확인합니다. 자산 값을 비교할 때는 공시 시점과 회계기간을 함께 보세요. 정정 공시가 있으면 동일 기간에 여러 값이 나올 수 있습니다.

[EDGAR 데이터 API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) · [User-Agent 기재 예시](https://www.sec.gov/about/webmaster-frequently-asked-questions) · [Fair Access](https://www.sec.gov/about/developer-resources)

### 6. 안전하게 확인하고 제출하기

- `python check_env.py`는 외부로 요청을 보내지 않습니다. 값의 존재와 기본 형식만 검사하므로 **입력됨**이 실제 인증 성공을 보장하지 않습니다. 예시 문자열도 실제 값으로 바꾸세요.
- ZIP의 코드는 비어 있지 않은 프로세스 환경변수를 우선 확인하고, 값이 없으면 `python-dotenv`로 현재 난이도의 `.env`를 읽습니다. `.env.example`은 읽지 않습니다. 다른 난이도에 저장한 설정은 자동 복사되지 않습니다.
- 파일을 바꿨는데 이전 설정이 적용되면 실행 중인 프로세스를 종료하세요. 기존에 Git Bash에서 설정한 값이 남아 있다면 해당 터미널에서 `unset NAVER_CLIENT_ID NAVER_CLIENT_SECRET SOCRATA_APP_TOKEN SEC_CONTACT_EMAIL` 후 다시 검사하세요. VS Code 실행 설정도 확인하세요.
- `.env`와 실제 값은 Git·제출 ZIP·보고서·캡처·채팅에서 제외합니다. `.gitignore`는 일반 압축 프로그램에 적용되지 않습니다. 폴더 전체를 압축하기 전에 숨김 파일까지 확인하세요. 키를 공유했다면 발급처에서 폐기하거나 재발급한 뒤 교체합니다.

[python-dotenv 사용 안내](https://saurabh-kumar.com/python-dotenv/)

### 강사 시연 순서

1. 개인 키가 없는 새 실습 폴더에서 `python check_env.py`를 실행합니다. 모든 값이 비어 있어도 `python check.py 3`가 통과하는지 보여 주세요.
2. `common/api_settings.py`의 `ENV_FILE`과 `setting`을 보고 어떤 난이도 폴더에서 어떤 값이 선택되는지 설명합니다. `dotenv_values`는 파일을 사전으로 읽으므로 무관한 항목을 프로세스 환경에 넣지 않습니다.
3. `common/config.py`의 `headers_for`에서 SEC는 `User-Agent`, NYC 311은 선택적인 `X-App-Token`을 구성하는 흐름을 확인합니다. 네이버는 `03_api_collection/optional/03_naver_local.py`에서 두 헤더를 만듭니다. 실제 발급값이나 헤더를 프로젝터에 띄우지 마세요.

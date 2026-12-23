# Day04 · 2026.12.23 · ETL과 데이터 파이프라인 · 수강생용

| 선택할 난이도 | 과제 | 적재 방식 | 확인할 차이 |
|---|---:|---|---|
| `01_basic` | 24개 | 한 행씩 INSERT | 실제로 추가한 행 수 |
| `02_intermediate` | 34개 | 최대 100행씩 INSERT | 마지막 배치와 생략 수 |
| `03_advanced` | 44개 | COPY와 임시 테이블 | 트랜잭션 내부 재검증 |

## 시작 순서

압축을 모두 풉니다. `Day04` 아래의 `previous_results`와 `semester_02_datasets` 위치를 유지하세요. 한 난이도만 선택해 VS Code로 열고 터미널 프로필을 **Git Bash**로 지정합니다. 아래 명령은 선택한 난이도 폴더 기준입니다.

Windows 11에서 기존 Python 가상환경을 활성화하고 VS Code 인터프리터도 같은 환경으로 선택합니다. 새 환경이 필요할 때만 `python -m venv .venv`와 `source .venv/Scripts/activate`를 차례로 실행합니다. Python 3.10 이상을 사용하며 실제 검수 버전은 3.13입니다.

```bash
python -c "import sys; print(sys.executable)"
python -m pip install -r ../requirements.txt
python ../check_environment.py
```

파일 검사는 위 단계로 시작할 수 있습니다. `source_hashes`가 `6/6`이고 `dry_bean`과 `base_check`가 `pass`인지 확인하세요. `db`와 `model`은 별도 옵션을 주기 전까지 `not_run`입니다. 2교시부터 실제 적재 및 검색을 수행하려면 상위 README의 DB와 모델 준비를 수업 전에 마치세요.

## 오늘 넘겨줄 두 결과

| 입력 | 저장과 검증 | 다음 수업에서 사용 |
|---|---|---|
| 12/21 Dry Bean 13,611행 | `structured_records`에서 식별자와 16개 측정값, 품종을 대조 | 12/28 DNN용 후보 사본 13,543행 × 17열 |
| 12/22 문서 59건 | 청크 427개를 E5로 인코딩하고 pgvector에서 검색 | Agent의 질의와 출처 추적 |

기존 Iris 150행은 `project.json`으로 연습합니다. Dry Bean은 `project.drybean.json`으로 별도 처리합니다. 두 설정은 문서와 청크를 공유합니다. 두 번째 실행에서 새 벡터가 0개여도 DB에서 기존 427개를 검증하면 정상입니다.

**12/21 수신 방식이 간단해졌습니다.** 새 Day04 폴더에서 1교시 과제를 채운 다음 `python dry_bean.py receive`로 동봉된 인계본을 받습니다. 본인 작업본이 있으면 `--day21`으로 지정하세요. 12/21 안내의 수동 복사 절차는 기존 Day04용입니다. 이 버전에서는 ZIP의 설정 파일을 유지하세요.

## 실제 환경 준비

이용 조건을 확인한 교육용 DB에서 실습합니다. 로컬 파일 확인만 하는 경우 이 설치 단계는 생략할 수 있습니다. 기존 torch와 CUDA 환경을 유지하고 부족한 의존성만 설치합니다.

```bash
python -m pip show torch sentence-transformers
python -m pip install -r ../requirements_db.txt
# 모델 패키지가 필요한 경우에만 아래 설치를 진행합니다.
python -m pip install -r ../requirements_model.txt
python -m pip check
```

### PostgreSQL과 pgvector

1. pgAdmin에서 **관리용 postgres DB**에 연결합니다. 기존 Agent/RAG 서비스 DB와 분리합니다. `sql/01_create_db.sql`의 `CREATE DATABASE day04_etl;`을 DB 생성 권한으로 Auto-commit 상태에서 한 번 실행합니다. 기존 day04_etl이 있다면 삭제하지 말고 교육용인지 확인합니다. 권한이 없다면 관리자가 실습 계정 소유의 DB를 생성합니다.
2. pgAdmin의 day04_etl Query Tool을 새로 엽니다. `SELECT current_database();` 결과가 `day04_etl`인지 확인. `SELECT name,default_version,installed_version FROM pg_available_extensions WHERE name='vector';` 결과가 없으면 서버용 pgvector 설치가 필요합니다. Python의 pgvector 패키지 설치와 다릅니다. 현재 PostgreSQL 서버 버전과 Windows 배포 파일을 맞춰야 합니다. 이번 코드는 pgvector 0.7 이상(public Schema)을 요구합니다.
3. 관리자가 `sql/02_enable_vector.sql`을 실행합니다. 기존 서버에 이미 extension이 활성화돼 있다면 해당 버전·Schema를 확인합니다. `sql/schema.sql`을 실제 교육용 DB에서 실행할 수 있습니다. DDL은 CREATE IF NOT EXISTS로 작성되며 기존 서비스 테이블 삭제는 하지 않습니다. 각 수강생의 로컬 실습 계정에는 해당 교육용 DB/Schema에서 필요한 생성·조회·삽입·임시 테이블 권한만 부여합니다.

## .env와 DB 접속 설정

기본 파일 실습에는 개인 API 키나 DB 접속값이 필요 없습니다. 실제 DB를 사용할 때 난이도 폴더에서 `cp -n .env.example .env`를 실행합니다. `-n`은 기존 설정을 보존합니다. VS Code로 `.env`를 열고 사용할 줄 앞의 `#`을 지운 다음 실제 값을 입력하세요.

| 항목 | 입력할 값과 확인 방법 |
|---|---|
| `PGHOST`, `PGPORT` | pgAdmin의 서버 연결 속성에서 호스트와 포트를 확인합니다. 로컬 기본 예시는 `127.0.0.1`과 `5432`입니다. |
| `PGDATABASE` | 교육용으로 생성한 `day04_etl`을 지정합니다. |
| `PGUSER` | 해당 DB에 접속 권한이 있는 PostgreSQL 역할 이름입니다. pgAdmin의 로그인 역할 또는 실습 계정 안내를 확인하세요. |
| `PGPASSWORD` | 개인 .env 파일에 PostgreSQL 비밀번호를 입력하세요. 작은따옴표로 감싸면 공백과 #을 포함할 수 있습니다. |
| `CONFIRM_USE_RIGHTS` | 교육용 적재와 임베딩 이용 조건을 확인한 후 true로 바꾸세요. 3~8교시의 F5 실행에 적용됩니다. 한 번만 허용하려면 터미널에서 --confirm-use-rights를 사용하세요. |
| `PGPASSFILE` | 비밀번호 파일을 기본 위치 외의 경로에 둘 때만 전체 경로를 지정합니다. |
| `DAY21_LEVEL` | 12/21에 실행한 개인 난이도 폴더입니다. 동봉본은 이 항목을 비워 둡니다. |
| `E5_REVISION` | 기본 캐시로 찾지 못할 때 로컬 스냅샷 폴더의 실제 40자리 커밋 ID를 지정합니다. |

선택한 난이도 폴더의 .env에 다음 항목을 설정합니다. 계정명과 비밀번호를 본인 값으로 바꾸세요. .env는 제출하거나 공유하지 않습니다.

~~~dotenv
PGHOST=127.0.0.1
PGPORT=5432
PGDATABASE=day04_etl
PGUSER=실습계정
PGPASSWORD='실제비밀번호'
CONFIRM_USE_RIGHTS=false
~~~

**선택 사항**　기존 pgpass.conf를 사용하는 경우에만 PGPASSWORD를 비워 둡니다. Windows 탐색기에서 `%APPDATA%\postgresql`을 열고 본인 계정만 사용할 수 있게 `pgpass.conf`를 준비합니다. 폴더가 없으면 해당 사용자 폴더 아래에 만드세요. 파일 한 줄의 형식은 `127.0.0.1:5432:day04_etl:실습계정:실제비밀번호`입니다. 호스트와 포트, 계정이 `.env`의 값과 일치해야 합니다. 확장자가 `.txt`로 덧붙지 않았는지도 확인합니다. 비밀번호는 강의 코드나 제출물에 적지 마세요.

실습은 `python-dotenv`로 지정한 항목만 읽습니다. 셸에 이미 설정한 변수가 파일보다 우선합니다. 예전 접속값이 남았다면 Git Bash에서 `unset PGHOST PGPORT PGDATABASE PGUSER PGPASSWORD PGPASSFILE CONFIRM_USE_RIGHTS` 후 다시 실행하세요. 개인 `.env`와 비밀번호 파일은 공유하지 않습니다.

```bash
python ../check_environment.py --db
```

## E5 모델 준비

기존 1학기 모델 `intfloat/multilingual-e5-small`을 재사용합니다. 인터넷 다운로드가 필요하면 강사 승인 하에 사전 준비 시간에 한 번 실행합니다. CPU용이며 원격 코드 실행을 허용하지 않습니다.
```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('intfloat/multilingual-e5-small', device='cpu', trust_remote_code=False)"
python ../check_environment.py --model
```
같은 Windows 계정/venv의 Hugging Face 캐시를 사용합니다. 사전 확인 결과의 실제 snapshot revision을 `.env`의 `E5_REVISION`으로 지정하면 모델 버전이 고정됩니다. 실행 중에는 local_files_only=True로 다운로드하지 않습니다. 모델 캐시 경로가 다르면 HF_HOME/HF_HUB_CACHE를 실제 기존 경로에 맞추세요. `--model`은 캐시와 모델 차원을 확인하며 실제 문서 추론은 4교시 preview에서 수행합니다. 모델 가중치는 ZIP에 포함하지 않습니다.


## 교시별 진행

선택한 폴더의 `README.md`를 순서대로 따라갑니다. `TODO_목록.md`와 각 교시 README가 과제 위치와 오류 대응을 안내합니다. `--confirm-use-rights`는 데이터 이용 조건을 확인한 경우에만 사용합니다.

## 8교시 검증과 전달

**실제 DB를 사용하는 수업**에서는 8교시의 Iris 실행과 검증을 먼저 끝낸 뒤 Dry Bean 실행과 검증을 연달아 진행합니다. 두 설정은 같은 교시의 최근 시도 기록을 갱신합니다. `08_etl_pipeline/outputs/latest_attempt.json`의 `folder`로 이동해 `etl_report.json`에서 `status=completed`, `quality.technical_complete=true`, `replay.passed=true`를 확인하세요.

실행 폴더의 `export_review/mapped_records.jsonl`은 13,611행입니다. `export_review/day28/` 아래의 CSV 두 개, JSON 명세, README를 모두 넘깁니다. `data/Dry_Bean_인계.md`에 12/28 복사 위치와 설정이 있습니다.

**파일 기반 예행연습**은 DB 또는 E5가 준비되지 않은 경우에 사용합니다. 1교시 인계본 수신과 필요한 과제를 완료한 뒤 실행하세요.

```bash
python day04_demo.py run --offline --config project.drybean.json
python dry_bean.py preview
python dry_bean.py verify
```

`outputs/dry_bean_preview/latest.json`의 실행 폴더에 별도 `day28/`이 생깁니다. 이 사본에는 `mode=offline_preview`를 기록합니다. `dry_bean.py verify`는 이 예행연습의 파일 검사입니다. 실환경 결과는 `08_etl_pipeline/verify_outputs.py`로 확인합니다. DB와 E5를 실행하지 않은 경우 해당 단계는 `not_run`입니다.

두 방식 모두 `review_required`와 `training_approved=false`를 유지합니다. `reports/Dry_Bean_인수인계서.md`에서 실제 실행, 승인 여부와 후속 조치를 구분하세요.

## 오류 해결

| 증상 | 확인 방법 |
|---|---|
| psycopg 없음 | 같은 python에서 ../requirements_db.txt 설치 확인 |
| OperationalError | Windows PostgreSQL 서비스, port, 계정, PGPASSWORD 또는 pgpass.conf, 접속 권한 확인 |
| vector 확장 없음 | 서버 pg_available_extensions와 대상 DB 활성화 확인 |
| Schema/PK/FK 오류 | day04_etl에서 schema.sql 및 기존 테이블 호환 여부 확인, 삭제로 해결하지 않음 |
| E5 캐시 없음 | 승인된 사전 다운로드, 사용자 계정, 캐시 경로, revision 확인 |
| Token 한도 초과 | Day03 Chunk 규칙 재검토, 원천 재전처리, 강제 잘라내지 않음 |
| 해시 불일치 | 원본 실행 폴더와 manifest 전체를 복사했는지 확인 |
| NotImplementedError | 해당 교시 TODO ID 및 힌트 확인 |
| Windows 한글 경로 | 짧은 루트 경로 권장(C:\workspace\Day04), JSON 경로는 / 사용 |

오프라인 검사 명령은 `--offline` 옵션을 사용합니다. 해당 단계는 DB/E5 not_run입니다. DB 접속과 실제 모델은 수업 환경에서 성공해야 합니다. 실행 증빙·실행 ID와 실제 값으로 문서를 작성하세요.


## 원천과 이용 조건

12/18 v4에서 필요한 6개 원본과 이용 조건을 함께 보존했습니다. 한 설정에서는 정형 원천 하나와 공통 비정형 원천 4개를 사용합니다. `semester_02_datasets/licenses`를 확인하세요. 수집 이력에서 weather와 USGS는 미실행으로 남겼습니다.

## 공식 참고 자료

- PostgreSQL INSERT: https://www.postgresql.org/docs/current/sql-insert.html
- psycopg 3: https://www.psycopg.org/psycopg3/docs/
- pgvector: https://github.com/pgvector/pgvector
- E5 모델 카드: https://huggingface.co/intfloat/multilingual-e5-small


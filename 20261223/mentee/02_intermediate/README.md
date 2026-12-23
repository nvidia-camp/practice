# Day04 · 02_intermediate · 수강생용 · 교시별 TODO 34개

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

`TODO_목록.md`에서 교시와 번호를 찾으세요. 코드의 지시문을 읽고 같은 번호의 BEGIN과 END 사이에 있는 미구현 예외를 본인 코드로 바꿉니다. 다른 교시를 미리 완성할 필요는 없습니다.

## 교시별 명령

### VS Code에서 F5로 실행할 때

강사가 교육용 데이터 적재와 임베딩 이용 조건을 확인했다면 선택한 난이도의 .env에 다음 한 줄을 설정합니다.

~~~dotenv
CONFIRM_USE_RIGHTS=true
~~~

파일을 저장하고 기존 디버깅을 종료한 뒤 03_relational_loading/load_data.py를 F5로 다시 실행합니다. 이 값은 3~8교시 실행에 적용됩니다. 터미널에서는 해당 실행에만 --confirm-use-rights를 지정할 수도 있습니다. 설정이 없거나 false이면 실제 적재를 시작하지 않습니다.

각 교시의 README에서 해당 과제를 먼저 완성합니다. `--confirm-use-rights`는 교육용 적재·임베딩 이용 조건을 확인한 경우에 사용합니다. 실제 DB나 E5를 준비하지 못했다면 교시별 파일 검사와 아래 예행연습을 진행합니다.

### 1교시 · ETL 설계 및 입력 확인

파일별 해시와 입력 수를 먼저 확인합니다. Iris와 Dry Bean에는 각각 원천 1개와 비정형 공통 원천 4개가 연결됩니다.

수신에 실패하면 12/21 전체 실행 폴더와 latest.json, handoff.json을 확인합니다. CSV만 복사하면 근거가 사라집니다.

```bash
python check_progress.py --through 1
```

#### 12/21 개인 작업본과 동봉본 중 하나 선택

1교시 과제를 먼저 구현하세요. 아래 두 방식 중 하나만 실행합니다. 12/21에서 `python dry_bean.py verify`를 통과했다면 같은 난이도의 폴더 또는 검증된 `handoff_…` 폴더를 지정하세요. 경로는 본인의 실제 위치로 고칩니다.

```bash
python dry_bean.py receive --day21 "C:/workspace/20261221_Structured_Data_Processing_v2_mentee/mentee/02_intermediate"
```

개인 작업본이 없다면 `.env`의 `DAY21_LEVEL`을 주석 처리하고 다음 명령을 씁니다.

```bash
unset DAY21_LEVEL
python dry_bean.py receive
```

명령 인수, 환경변수, 동봉본 순으로 선택합니다. `outputs/day21/latest.json`의 `origin`은 개인 작업본이면 `personal`, 기본 검수본이면 `bundled`입니다. 개인 경로 또는 해시 확인이 실패하면 자동 전환하지 않습니다. 경로와 원천을 복구해 다시 수신하세요. 기본 검수본은 12/21 Basic에서 만든 동일한 표를 세 난이도가 공유합니다. 각자 선택한 12/23 난이도의 적재 방식이 적용됩니다.

**기본 과제**

```bash
python day04_demo.py audit
```

**Dry Bean 연계**　같은 난이도 폴더에서 아래 명령도 실행합니다.

```bash
python day04_demo.py audit --config project.drybean.json
```

### 2교시 · PostgreSQL·pgvector·Schema

실제 DB에 접속해 pgvector와 13개 테이블의 열, 기본 키, 외래 키를 검사합니다. 두 정형 테이블은 source_files를 참조합니다.

서버의 vector 확장과 Python 드라이버를 구분하세요. 관리용 postgres가 아닌 교육용 day04_etl에서 활성화했는지 확인합니다.

```bash
python check_progress.py --through 2
```

**기본 과제**

```bash
python day04_demo.py dbcheck
```

### 3교시 · Extract·Transform·관계형 적재

기본 Iris 적재 후 별도 설정으로 Dry Bean도 적재합니다. sample_id는 정수, 측정값 16개는 실수, Class는 문자열입니다. `sql/verify_drybean.sql`로 13,611개 고유 ID와 품종 7개를 확인합니다.

품종, 식별자를 측정값에 넣지 마세요. AspectRation은 원천 철자입니다. 적재 완료 후에는 생략 수까지 합쳐 시도 수와 대조합니다.

```bash
python check_progress.py --through 3
```

**기본 과제**

```bash
python day04_demo.py relational --confirm-use-rights
```

**Dry Bean 연계**　같은 난이도 폴더에서 아래 명령도 실행합니다.

```bash
python day04_demo.py relational --config project.drybean.json --confirm-use-rights
```

### 4교시 · E5 Embedding

청크 본문은 passage, 검색어는 query 접두어를 사용합니다. 입력 n건이 n × 384 벡터인지 확인합니다. Dry Bean 숫자는 E5에 전달하지 않습니다.

캐시가 없으면 같은 Windows 계정에서 사전 준비를 다시 합니다. 토큰 초과 시 몰래 잘라내지 말고 12/22 분할 기준을 확인합니다.

```bash
python check_progress.py --through 4
```

**기본 과제**

```bash
python day04_demo.py encode-preview --confirm-use-rights
```

### 5교시 · Vector 적재 및 검색

문서 청크 427개와 모델 키를 연결합니다. 검색 결과의 출처, 위치, 거리를 함께 봅니다. 같은 모델은 두 정형 설정에서 벡터를 재사용합니다.

새로 만든 벡터 수만 보지 마세요. 기존 데이터가 있으면 신규 0건일 수 있습니다. 현재 모델 키 기준으로 조회합니다.

```bash
python check_progress.py --through 5
```

**기본 과제**

```bash
python day04_demo.py embedding --confirm-use-rights
python day04_demo.py search --confirm-use-rights --query "How do I configure nginx?"
```

### 6교시 · 증분 적재·멱등성

임시 표에서 PDF 426건, HTML 추가 1건, 같은 입력 재시도 0건을 확인합니다. 통합 실행에서는 정형 데이터도 반복 검증합니다.

중복 측정값 68쌍과 동일 키 재삽입은 다른 문제입니다. 생략 수가 기존 측정값을 삭제한 개수라는 뜻은 아닙니다.

```bash
python check_progress.py --through 6
```

**기본 과제**

```bash
python day04_demo.py incremental --confirm-use-rights
```

### 7교시 · 품질검증 및 Rollback

원본 범위에서 품질 규칙과 DB 조회 결과를 대조합니다. 측정값이 같고 정답이 다른 행은 처리를 중단합니다. 현재 68쌍의 정답은 모두 HOROZ입니다.

verify는 읽기 전용입니다. ETL-008은 8교시에서 재실행한 뒤 판정합니다. rollback의 임시 FK 오류는 의도한 검증 사례입니다.

```bash
python check_progress.py --through 7
```

**기본 과제**

```bash
python day04_demo.py verify --confirm-use-rights --with-model
python day04_demo.py rollback --confirm-use-rights
```

**Dry Bean 연계**　같은 난이도 폴더에서 아래 명령도 실행합니다.

```bash
python day04_demo.py verify --config project.drybean.json --with-model --confirm-use-rights
```

### 8교시 · 통합 ETL 프로젝트

Iris의 main과 검증을 먼저 마친 뒤 Dry Bean의 main과 검증을 이어서 실행합니다. 원본 13,611행과 학습 후보 13,543행의 차이를 duplicate_pairs.csv로 설명합니다.

최신 실행이 실패했다면 해당 etl_report.json부터 확인하세요. 두 설정의 검증 순서를 섞지 마세요. 파일만 검사한 결과에 실제 DB 적재 성공을 표시하지 않습니다.

```bash
python check_progress.py --through 8
```

**기본 과제**

```bash
python 08_etl_pipeline/main.py --confirm-use-rights
python 08_etl_pipeline/verify_outputs.py --confirm-use-rights
```

**Dry Bean 연계**　같은 난이도 폴더에서 아래 명령도 실행합니다.

```bash
python 08_etl_pipeline/main.py --config project.drybean.json --confirm-use-rights
python 08_etl_pipeline/verify_outputs.py --config project.drybean.json --confirm-use-rights
```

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

## 제출 전 검사



```bash
python check_progress.py
python -m unittest discover -s tests -v
```

검사 60개는 파일과 함수 동작을 확인합니다. DB 조회와 문서 판단은 별도로 검토합니다. `reports/README.md`를 확인하세요. 자율 데이터는 별도 폴더의 사본에서 `자율데이터_사용안내.md`에 따라 실습합니다.

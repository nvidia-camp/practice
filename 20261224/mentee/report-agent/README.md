# Fullstack Report Agent

5~6교시의 완성본입니다. 상위 Day05_Guide.html의 5교시부터 실행합니다. Windows 18용 pgvector는 해당 PostgreSQL 인스턴스에 설치돼 있어야 합니다. 이 앱은 별도 report_local에서 시작합니다. 오전 폴더와 백업은 건드리지 않습니다.

## 서버와 데이터
- `frontend/index.html`은 첫 화면, `style.css`는 배치, `app.js`는 상대 경로로 전송·조회하는 UI입니다. 서버는 `app/main.py`, E5 평균 풀링과 문장 추출은 `app/agent.py`에 있습니다.
- 11월 20일 schema.sql을 재사용하고 6종 분류만 넣습니다. 이번 화면은 DAILY_WORK 등록에 집중합니다. 공통 정보, 상세, 임베딩을 같은 트랜잭션에 저장합니다. 무료 추출 요약은 제목·개요와 겹치는 단어와 위치를 기준으로 원문 두 문장까지 고릅니다.
- `requirements.txt`는 두 환경의 패키지 목록입니다. CPU용 다국어 E5에서 저장에는 passage, 검색에는 query 접두어를 붙입니다. 원 모델과 토크나이저는 `models/`에 있습니다. `python prepare_model.py`는 파일을 SHA-256으로 확인하고 누락 시 내려받습니다.
- `python setup.py local`은 `.env.local`을 작성합니다. `python setup.py docker`는 `.env`를 생성합니다. 두 파일에는 서로 다른 접속값을 쓰고 공유하지 않습니다.
- `sql/init_local.sql`은 전용 DB에 계정·스키마·권한을 준비합니다. `sql/00_writer.sql`은 A의 빈 Docker DB에 앱 계정만 만듭니다. 복원 후 `sql/grants.sql`을 실행합니다. B는 별도 database/ SQL로 빈 볼륨에 예시만 넣습니다.
- `POST /api/v1/reports`의 입력은 examples/local.json입니다. 제목 검색은 `GET /api/v1/reports?q=LOCAL`, 의미 검색은 `GET /api/v1/reports?mode=semantic&q=교육망`입니다. `GET /api/v1/reports/1`로 조회한 뒤 `GET /api/v1/reports/1/summary`로 출처를 확인합니다. 번호는 실제 값으로 바꿉니다. `GET /health`에서 모델과 DB 준비 상태를 봅니다.

## 전달용 ZIP 자동 생성

A의 웹과 DB가 실행 중인 프로젝트 루트에서 `python pack.py s07 v1`을 실행합니다. s07은 전달자 번호입니다. 이 명령이 실행 이미지에 태그를 지정해 images.tar를 만들고 `ReportAgent-s07-v1/`의 실행 양식과 검증한 모델을 더해 `out/ReportAgent-s07-v1.zip`을 완성합니다. 양식 폴더명은 그대로 두세요. s08 v2를 입력하면 ZIP 안의 이미지와 프로젝트 이름도 그에 맞춰 바뀝니다. 새 버전은 B의 별도 DB 볼륨으로 시작합니다.

## 68쪽 수동 저장 실습

아래는 s07의 첫 버전 전용입니다. 다른 번호는 자동 생성을 사용하세요. 자동으로 이미 생성했다면 반복하지 않습니다. 태그가 다른 이미지에 쓰이는 경우 중지하고 새 버전을 사용합니다.

```bash
web_id=$(docker inspect --format '{{.Image}}' "$(docker compose ps -q web)") &&
db_id=$(docker inspect --format '{{.Image}}' "$(docker compose ps -q db)") &&
docker image tag "$web_id" d05-s07/web:v1 &&
docker image tag "$db_id" d05-s07/db:pg18-v1
test ! -e ReportAgent-s07-v1/images.tar &&
docker image save -o ReportAgent-s07-v1/images.tar d05-s07/web:v1 d05-s07/db:pg18-v1 &&
ls -lh ReportAgent-s07-v1/images.tar
docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' d05-s07/web:v1 d05-s07/db:pg18-v1
python pack.py s07 v1 --manual
```

전달물은 out의 ZIP입니다. images.tar에는 모델 바인드 마운트, DB 볼륨, 실제 암호가 들어가지 않습니다. ZIP 검증 파일은 images.txt와 manifest.sha256입니다. 최종 ZIP 해시는 별도로 알려 줍니다. 수신자는 새 폴더에 풀고 bash start.sh를 실행합니다.

## 사용 범위
인증이 없는 수업용 앱입니다. 외부 공개와 실데이터 사용을 피하고 짝의 IP만 임시 허용합니다. 로그에 검색어가 남을 수 있습니다. PostgreSQL 관리자는 초기 설정과 백업에만 사용합니다.

[E5 모델 카드](https://huggingface.co/intfloat/multilingual-e5-small), [pgvector](https://github.com/pgvector/pgvector), [PostgreSQL 이미지 초기화](https://github.com/docker-library/docs/blob/master/postgres/README.md), [Docker Compose](https://docs.docker.com/compose/), [이미지 저장](https://docs.docker.com/reference/cli/docker/image/save/), [이미지 등록](https://docs.docker.com/reference/cli/docker/image/load/)

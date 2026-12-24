# Docker로 이전하고 짝에게 넘기기
6교시 57~73쪽. 8분 개념, 12분 시연, 30분 실습입니다. 두 사람이 각자 A로 배포하고 상대가 만든 ZIP을 B로 실행합니다.

> 번호 예시입니다. 내 번호 s07과 짝 번호 s08을 실제 번호로 바꾸세요. 양식 폴더명은 고정입니다. HTML 안내서에서 짝 번호를 지정하면 명령에 반영됩니다.

## 원본을 백업하고 파일 구분하기
새 창이라면 5교시의 터미널 복귀 명령부터 실행합니다. 작업 위치는 계속 `mentee/report-agent`입니다. 5교시 DB를 다른 용도로 쓰지 마세요. `local.dump`는 구조와 데이터, `local.list`는 항목 목록입니다. 기존 백업이 있다면 덮어쓰지 말고 새 이름을 정해 복원 명령에도 똑같이 반영합니다.


```bash
export PATH="/c/Program Files/PostgreSQL/18/bin:$PATH"
mkdir -p backups
test ! -e backups/local.dump &&
  pg_dump -h 127.0.0.1 -U postgres -d report_local -Fc -f backups/local.dump &&
  pg_restore --list backups/local.dump > backups/local.list &&
  grep -E 'report_read_view|TABLE DATA.*reports|report_embeddings' backups/local.list
```


목록에 뷰와 두 테이블의 데이터 항목이 있더라도 복원이 완료된 것은 아닙니다. 실제 복원과 ID 대조까지 진행합니다.

## Dockerfile에서 파일이 어디로 가는지 찾기
|대상|역할과 확인 방법|
|---|---|
|Dockerfile|빌드 명령을 적은 텍스트입니다. 더블클릭으로 서비스를 켤 수 없습니다.|
|requirements.txt|pip가 설치할 패키지와 버전입니다. COPY가 읽어 이미지 안에 복사한 뒤 RUN으로 설치합니다.|
|app/와 frontend/|서버와 HTML·CSS·JS 원본입니다. COPY가 읽는 경로에 실제 파일이 필요합니다.|
|.dockerignore|빌드 시 원본 범위를 제한합니다. 이 앱은 허용한 소스만 복사합니다.|
|Docker Image|빌드한 읽기 전용 파일과 기본 실행 정보입니다. 여러 컨테이너가 같은 이미지를 쓸 수 있습니다.|
|Docker Container|개별 ID와 쓰기 영역을 가진 실행 단위입니다. DB 데이터는 별도 볼륨에 둡니다.|
|compose.yaml|A에서는 build로 이미지를 만들고, B에서는 image로 전달받은 버전을 지정합니다.|
|.env.example과 .env|예시는 공유할 변수 목록입니다. 실제 값은 각자 생성하고 공유하지 않습니다.|

`COPY frontend/ frontend/`에 적힌 경로만 건네면 빌더가 읽을 원본이 없어 실패합니다. 폴더가 있어도 app/main.py가 없으면 서버를 시작할 때 모듈을 불러오지 못합니다. RUN은 빌드 중에 실행하고 CMD는 컨테이너의 기본 명령을 지정합니다.

## A의 개발용 DB만 먼저 실행하기
5교시와 동일한 교육망 IP를 입력합니다. `python setup.py docker`가 `.env`에 LAN_IP와 서로 다른 암호를 생성합니다. 다시 시작할 때는 기존 암호를 보존합니다. 같은 이름의 타인 프로젝트나 기존 볼륨이 보이면 초기화와 복원을 중단합니다. 아래 두 점검 명령의 결과를 확인한 뒤 설정을 만드세요.

```bash
docker compose ls -a
docker volume ls --filter label=com.docker.compose.project=d05-dev-report
```

본인의 첫 실행일 때만 다음 명령으로 .env를 만듭니다. 이미 있으면 직접 열어 LAN_IP만 확인합니다.

```bash
python setup.py docker
```


```bash
docker compose config --quiet &&
  docker compose build web &&
  docker compose up -d --wait db &&
  docker compose ps
```



```bash
docker compose exec -T db psql -X -U postgres -d report_docker -c "
SELECT current_database(), to_regclass('public.reports') AS reports;
SELECT tablename FROM pg_tables WHERE schemaname = 'public';"
```


출력은 `report_docker`, reports 칸은 공란, public 테이블은 0개여야 합니다. 기존 테이블이 있다면 복원하지 마세요. 본인의 이전 복원 결과라면 다음 대조 단계로 갑니다. PostgreSQL 18의 명명 볼륨은 `/var/lib/postgresql`에 연결됩니다.

## 비어 있는 대상에만 복원하고 대조하기
아래 두 명령을 한 블록으로 실행합니다. 첫 명령은 원본의 소유자와 권한을 제외하고 한 트랜잭션으로 복원합니다. 이어지는 `grants.sql`이 앱 계정에 필요한 권한을 부여합니다. 권한 명령만 실패했다면 원인을 수정한 뒤 권한 명령만 다시 실행합니다.


```bash
docker compose exec -T db pg_restore -U postgres -d report_docker \
  --no-owner --no-privileges --single-transaction < backups/local.dump &&
docker compose exec -T db psql -X -U postgres -d report_docker \
  -v ON_ERROR_STOP=1 < sql/grants.sql
```



```bash
docker compose exec -T db psql -X -U postgres -d report_docker -v ON_ERROR_STOP=1 -c "
SELECT current_database(), count(*) AS total FROM report_read_view;
SELECT v.report_id, v.title, v.author, v.content, v.index_status,
       (e.report_id IS NOT NULL) AS has_vector
FROM report_read_view v LEFT JOIN report_embeddings e USING (report_id)
WHERE v.title IN ('LOCAL-08-01', 'DOCKER-08-02')
ORDER BY v.report_id;"
```


복원 직후에는 N건과 원래 ID가 유지됩니다. 새 글을 쓰기 전후에 같은 쿼리를 사용합니다. 제목을 변경했다면 WHERE도 고치세요.

## 짝이 8080에서 보고서 추가하기
승인된 교육망에서 짝의 IP에만 8080을 임시 허용합니다. 아래 명령으로 웹을 켭니다. 처음에는 준비 중일 수 있으므로 `docker compose ps`에서 healthy를 확인합니다.


```bash
docker compose up -d web
docker compose ps
docker compose logs --tail 30 web
```


A의 실제 주소 `http://192.168.10.23:8080/`를 B가 엽니다. **Docker / report_docker** 표시를 확인하고 기존 글을 찾습니다. 짝의 서버를 사용할 때는 `DOCKER-07-02`와 `peer07`로 작성합니다. 내 서버에 짝이 쓴 글은 `DOCKER-08-02`입니다. 5교시와 같이 예시 채우기 → 제목·별칭과 본문 수정 → 보고서 저장 → POST 201과 ID 기록 → 새로고침과 재조회 순으로 확인합니다. A는 위 SQL로 다시 대조합니다. 한 건만 썼다면 Docker는 N+1, Windows 원본은 N입니다.


```bash
docker compose ps -q db web
```


```bash
docker compose up -d --force-recreate --wait db web &&
  docker compose ps
docker compose ps -q db web
```


처음 2개의 ID와 새 ID를 대조합니다. `docker compose ps`에서 두 서비스 모두 healthy인지 확인합니다. 앞의 복원 대조 단계에서 사용한 SELECT 두 문장이 든 명령으로 두 행을 다시 조회합니다. 컨테이너 ID는 바뀌지만 두 글의 번호와 본문은 그대로인지 확인합니다. **아직 A를 끄지 않습니다.** 다음 단계가 실행 중인 컨테이너의 이미지 ID를 사용합니다.

## A가 실행용 ZIP 만들기
먼저 Dockerfile, 앱 소스, .dockerignore에 비밀이나 개인 파일이 섞이지 않았는지 확인합니다. ZIP에는 개발 소스 폴더 전체나 실제 DB를 넣지 않습니다. Git Bash에서 `python pack.py`를 실행할 때 s07 값은 전달자의 수업 번호입니다. 이미 만든 버전은 v2처럼 올립니다.

```bash
python pack.py s07 v1
```

`out/ReportAgent-s07-v1.zip`과 SHA-256을 확인합니다. `out` 아래의 ZIP 하나만 전달하고 해시는 다른 신뢰 경로로 알려 줍니다. 프로젝트 루트의 전달 양식 폴더는 조립 전 원본입니다. **받는 사람은 완성 ZIP을 사용합니다.**

|ZIP 안의 이름|실행할 때의 용도|
|---|---|
|images.tar|docker image save로 저장한 web과 db 이미지 및 태그입니다.|
|images.txt, manifest.sha256|이미지 ID와 플랫폼, 각 전달 파일의 해시를 확인합니다.|
|compose.yaml|웹 18081, 내부 DB, 읽기 전용 모델과 전용 DB 볼륨을 연결합니다.|
|.env.example|B가 첫 실행에 설정을 만들 때 읽는 견본입니다. 실제 .env는 넣지 않습니다.|
|database/|빈 DB에서 00 계정, 10 스키마, 20 예시, 30 권한 순으로 적용합니다.|
|models/|E5의 model.onnx, tokenizer.json과 사용 조건을 담은 NOTICE.txt입니다.|
|start.sh, stop.sh|Git Bash가 준비·기동과 종료를 담당하는 명령 파일을 읽습니다.|
|README.md|사람이 읽는 실행 방법과 시험 입력, 기대 결과, 버전 정보입니다.|

**표의 두 검증 파일까지 모두 10개 항목입니다.** images.txt와 manifest.sha256을 빼거나 개발용 폴더를 직접 압축하면 시작 단계에서 멈춥니다. s07 이름의 원본 양식 폴더는 변경하지 마세요. 강의 68쪽의 수동 명령은 `report-agent/README.md`에 별도로 있습니다. 자동과 수동 중 한 번만 진행합니다. pack.py가 이미지와 함께 실제 설정을 묶는 과정을 확인합니다.

## B가 받은 ZIP으로 한 번에 시작하기
A의 두 글과 ZIP을 확보한 뒤 A의 개발 폴더에서만 아래 명령을 실행하고 8080 임시 허용을 해제합니다.


```bash
docker compose down
docker compose ps -a
```


B는 전달받은 ZIP이 있는 폴더에서 Git Bash를 엽니다. `ls -lh`로 파일명을 확인합니다. 아래 명령은 짝의 ZIP 기준이며 v2를 받았다면 v1을 v2로 고칩니다. 해시 앞 64자리가 다르면 실행하지 않습니다.

```bash
sha256sum ReportAgent-s08-v1.zip
```

신뢰할 수 있는 ZIP을 `C:\workspace\received` 같은 새 폴더에 모두 풉니다. README.md, 스크립트와 Compose를 검토하고 start.sh가 보이는 폴더에서 Git Bash를 엽니다. Docker Desktop의 Linux 엔진과 Git Bash가 필요합니다. Python, DB와 소스 빌드는 필요 없습니다.


```bash
bash start.sh
```


단계 표시를 관찰합니다. 파일과 플랫폼 확인 → B의 암호 최초 생성 → 이미지 등록과 ID 확인 → DB 준비 → 웹 기동 → 첫 화면 응답 확인 순서입니다. `docker load`만으로는 컨테이너가 시작되지 않습니다. DB와 서비스 기동에는 `docker compose up -d --no-build --pull never --wait`를 사용합니다.

## B의 데이터로 독립 실행 증명하기
A의 개발 서버가 내려갔는지 확인한 뒤 B가 [127.0.0.1:18081](http://127.0.0.1:18081/)에서 SAMPLE-01을 찾습니다. A의 원본 두 글은 전송되지 않습니다. B가 `HANDOFF-07-03`과 별칭 `peer07`를 입력하고 새 본문을 저장합니다. ID와 출처를 확인합니다. 아래 SQL의 제목은 방금 저장한 값과 같아야 합니다.


```bash
docker compose ps
docker compose logs --tail 20 web
docker compose exec -T db psql -X -U postgres -d report_docker -c "
SELECT report_id, title, author FROM report_read_view
WHERE title = 'HANDOFF-07-03' ORDER BY report_id;"
```


```bash
bash stop.sh && bash start.sh
```


재시작 후 위 조회 명령을 다시 실행하고 브라우저를 새로고침합니다. 같은 번호와 본문이 남고 SAMPLE-01이 한 건인지 확인합니다. 아래 쿼리의 두 건수가 각각 1이어야 합니다. A의 글은 이 DB로 전달되지 않습니다.

```bash
docker compose exec -T db psql -X -U postgres -d report_docker -c "SELECT title, count(*) FROM report_read_view WHERE title IN ('SAMPLE-01','HANDOFF-07-03') GROUP BY title ORDER BY title;"
```

 아래 명령으로 받은 프로젝트만 내립니다. DB가 필요하면 원래 폴더, 암호와 볼륨을 유지합니다.

```bash
bash stop.sh
```

## 완료 확인
- [ ] 복원 직후 N건, 추가 후 N+1건을 확인했습니다.
- [ ] 재생성한 웹과 DB에서 같은 ID 두 개를 찾았습니다.
- [ ] A와 B 양쪽 역할로 ZIP 전달과 한 줄 기동을 마쳤습니다.
- [ ] A를 멈춘 뒤 B가 새 글을 저장하고 재시작 후 다시 조회했습니다.

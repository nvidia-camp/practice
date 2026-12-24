# Day05 (12/24) 실습 핵심 요약

강사님 `mentee/guide` 00~10 기준으로 **직접 해야 할 일과 확인할 결과만** 남겼습니다. 막히면 원문 가이드를 봅니다.

- `s07` = 내 번호, `s08` = 짝 번호. 실제 번호로 바꿉니다.
- 명령은 모두 **Git Bash**에서 실행합니다. 컨테이너 안에서 실행하는 명령은 따로 표시했습니다.
- 사전 준비: Docker Desktop(→ `Docker_Desktop_설치_가이드.md`), Python 3.13, Windows PostgreSQL 18 + pgvector

---

## 오전 · `mentee/project` (11/27 Agent를 GPU Docker로)

### 0. 준비
- VS Code로 `mentee/project`를 열고 **새 터미널**이 Git Bash인지 확인합니다.
- 11/27 완성본 경로를 입력합니다. 내 완성본이 없으면 `mentor/sample_day30`을 씁니다.
```bash
{ read -r -p 'app 상위 폴더 경로 > ' src; src=$(cygpath -u -- "${src//\"/}"); }
python import_day30.py "$src"            # 미리보기
python import_day30.py "$src" --apply
python lab.py identity                   # app_id 메모
sha256sum "$src/app/agent.py" app/agent.py   # 두 해시가 같아야 함
```

### 1. 1교시 · 첫 컨테이너
```bash
docker version                           # Client·Server 둘 다
docker info --format '{{.OSType}}'       # linux
docker run --rm python:3.13-slim python -c "import sys,platform; print(sys.version.split()[0],platform.system())"   # 3.13.x Linux
docker run -dit --name d05-first python:3.13-slim bash
docker stop d05-first; docker ps -a --filter name=d05-first      # Exited
docker start d05-first; docker ps --filter name=d05-first        # Up
docker stop d05-first; docker rm d05-first
docker run --rm --gpus all python:3.13-slim nvidia-smi           # GPU 이름 보임
```

### 2. 2교시 · 컨테이너에서 코딩
- `tasks.json`의 `02_workdir` TODO를 채웁니다. 슬래시로 시작하는 컨테이너 경로입니다.
```bash
python lab.py dev gpu
docker exec -it day05-dev-gpu bash
```
- **컨테이너 안에서:** `pip install -r requirements-dev.txt` → `pip check`(`No broken requirements found.` 확인) → 가이드의 `check_dev.py` 블록을 붙여넣고 실행합니다.
- VS Code 확장에서 **Dev Containers**(Microsoft)를 확인합니다. 없으면 설치하고 VS Code를 껐다 켭니다. 이 확장이 없으면 아래 메뉴가 보이지 않습니다.
- `Ctrl+Shift+P` → **Dev Containers: Attach to Running Container** → `day05-dev-gpu` → `/workspace`를 열고 `print("LOCAL OK")`를 추가해 실행합니다.
- `exit`로 나와서 정리합니다.
```bash
docker stop day05-dev-gpu; docker rm day05-dev-gpu
test -f lab-dev/check_dev.py && echo OK  # 컨테이너를 지워도 파일은 남음
```

### 3. 3교시 · GPU 이미지와 DB
- `tasks.json`의 TODO 3개: `03_local_device`(compose.gpu.yaml의 DEVICE), `03_db_host`(compose.yaml의 DB 서비스 이름), `04_container_port`(Dockerfile의 EXPOSE)
```bash
python lab.py init gpu s07
python lab.py build        # device=cuda:0, tensor=[2.0, 4.0]
python lab.py db && python lab.py ps     # db healthy
python lab.py seed         # 처음 한 번만
python lab.py models       # e5_shape=[1,384], rerank_verified=true
python lab.py index && python lab.py reader && python lab.py verify-db   # 180 / 180 / reader_write=false
python lab.py probe        # reports=[1], model_calls=0
```

### 4. 4교시 · 노트북을 서버로 (짝과 교대)
```bash
ipconfig.exe               # Wi-Fi·이더넷 IPv4 확인
read -r -p '내 IPv4 > ' ip
python lab.py tls "$ip"
python lab.py serve && python lab.py ps   # agent 실행 중, 18080→8000
python lab.py share        # 짝에게 줄 정보
mkdir -p peers && cp outputs/s07-gpu.crt peers/
python lab.py token        # 화면 공유를 끄고 확인
python lab.py peer         # 내 서버 먼저: 127.0.0.1
```
- 짝에게 **`.crt` 파일 + IP + 서비스 ID + app_id**를 전달합니다. 토큰은 따로 비공개로 알려 주고, 인증서 지문은 직접 만나서 대조합니다.
- 짝 서버 확인: 받은 `.crt`를 `peers/`에 넣고 `python lab.py peer`를 실행합니다(`device=cuda:0`, `eligible_vectors=180`).
- 유료 질의는 **승인을 받았을 때만** 합니다. `paid-on` → 짝이 `ask` 1회 → 결과와 관계없이 바로 `paid-off`. 승인이 없으면 `not_run`으로 기록합니다.
```bash
python lab.py recreate && python lab.py peer   # 재생성 후에도 180건
python lab.py export && sha256sum transfer/day05.zip
python lab.py down
```

---

## 오후 · `mentee/report-agent` → `mentee/daily` (짝 A·B 교대)

### 5. 5교시 · 보고서 앱 (Windows PostgreSQL)
- VS Code로 `mentee/report-agent`를 엽니다.
```bash
export PATH="/c/Program Files/PostgreSQL/18/bin:$PATH"
python -m venv .venv && source .venv/Scripts/activate
python -m pip install -r requirements.txt && python -m pip check
python prepare_model.py    # 모델 OK, vector 1행
createdb -h 127.0.0.1 -U postgres report_local &&
  psql -X -h 127.0.0.1 -U postgres -d report_local -v ON_ERROR_STOP=1 -f sql/init_local.sql   # 마지막에 COMMIT
python setup.py local      # 앱 암호 입력
read -r -p '내 IPv4 > ' LAN_IP
python -m uvicorn app.main:app --host "$LAN_IP" --port 8000 --env-file .env.local
```
- 방화벽에서 **짝 IP 한 개만** 8000 포트를 임시로 허용합니다.
- 짝이 `http://내IP:8000/`에서 **예시 채우기** → 제목 `LOCAL-07-01`, 별칭 `peer07` → 저장합니다(POST 201, ID 기록).
- A는 pgAdmin에서 짝의 글(`LOCAL-08-01`)이 `ready`, `has_vector=true`인지 확인합니다.
- Ctrl+C로 서버를 끄고 8000 허용을 해제합니다.

### 6. 6교시 · Docker로 이전하고 짝에게 넘기기
```bash
mkdir -p backups && pg_dump -h 127.0.0.1 -U postgres -d report_local -Fc -f backups/local.dump
python setup.py docker
docker compose build web && docker compose up -d --wait db
docker compose exec -T db pg_restore -U postgres -d report_docker --no-owner --no-privileges --single-transaction < backups/local.dump &&
docker compose exec -T db psql -X -U postgres -d report_docker -v ON_ERROR_STOP=1 < sql/grants.sql
docker compose up -d web && docker compose ps     # healthy
```
- 짝이 `http://내IP:8080/`에서 `DOCKER-07-02` 작성 → DB 건수가 N+1이 되는지 확인합니다.
```bash
docker compose up -d --force-recreate --wait db web   # 재생성 후에도 글 유지
python pack.py s07 v1      # out/ReportAgent-s07-v1.zip + 해시
docker compose down        # A 서버 끄기
```
- **B(받는 쪽):** 해시 대조 → 새 폴더에 압축 해제 → `bash start.sh` → `http://127.0.0.1:18081/`에서 `HANDOFF-07-03` 작성 → `bash stop.sh && bash start.sh` 후에도 남아 있는지 확인합니다.

### 7. 7교시 · 내 서비스를 Docker로
- 내 프로젝트를 쓰거나, 없으면 `mentee/daily`(단어 빈도 앱)를 씁니다.
- `mentee/forms/04_검증기록.md`에 **짝이 할 일과 기대 결과**를 먼저 적습니다.
```bash
test ! -e Dockerfile && cp Dockerfile.practice Dockerfile   # TODO 2곳 작성 (COPY 2줄, CMD)
read -r -p '내 IPv4 > ' LAN_IP
docker build -t daily-app:v1 . &&
docker run -d --name daily-web -p "${LAN_IP:?}:8090:8000" daily-app:v1
docker logs --tail 30 daily-web
```
- "봄 여름 봄"을 입력해 봄 2, 여름 1이 나오고 로그에 `total=3 unique=2`가 남으면 됩니다.
```bash
python pack.py s07 v1      # out/Daily-s07-v1.zip + 해시
```
- 서비스가 여러 개면 `mentee/custom`을 복사해 `python assemble.py`를 씁니다.

### 8. 8교시 · 짝 검증과 인계
1. 짝이 `http://내IP:8090/`에서 직접 입력합니다. A는 `docker logs --tail 30 daily-web`으로 확인합니다.
2. A가 `docker stop daily-web`으로 서버를 끄고 ZIP과 해시를 전달합니다.
3. B: `sha256sum Daily-s08-v1.zip` 대조 → 새 폴더에 압축 해제 → `bash start.sh` → `http://127.0.0.1:18090/`에서 **"가을 겨울 가을"**(새 입력)이 처리되는지 확인합니다.
4. B: `bash stop.sh`로 끕니다. 역할을 바꿔 한 번 더 합니다.
- 최종 12개 점검: 원문 `guide/08` 맨 아래

---

## 제출과 종료
- **제출:** ① B가 실제로 실행한 ZIP ② `forms/03_서비스_배포_및_운영_명세서`(10개 항목)
- **제외:** `.env`, 키, 토큰, DB 백업, 다시 압축한 폴더
- **종료:** 받은 폴더마다 `bash stop.sh`, 내 개발 서비스 중지, 방화벽 임시 허용 해제

## 막히면
```bash
pwd; ls -a
docker compose ps -a
docker compose logs --tail 25
```
→ 첫 오류 한 줄을 기록하고 원문 `guide/09_오류해결.md`를 봅니다. **볼륨 삭제나 DB 재초기화부터 하지 않습니다.**

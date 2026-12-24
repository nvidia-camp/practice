*Day05 (12/24) 명령어 정리*

`s07` = 내 번호, `s08` = 짝 번호로 바꿔서 실행
`[PC]` = Git Bash, `[컨테이너]` = docker exec로 들어간 뒤 (`root@…#`)
오전 = `mentor/solution`, 오후 = `mentee/report-agent`, `mentee/daily`

---

*0교시 · 준비*

`[PC]`
```
cd /c/workspace/practice_assignment/20261224/mentor/solution
python lab.py identity
```

---

*1교시 · 첫 컨테이너*

`[PC]` 한 줄씩
```
docker version
docker info --format '{{.OSType}}'
docker run --rm python:3.13-slim python -c "import sys,platform; print(sys.version.split()[0],platform.system())"
docker run -dit --name d05-first python:3.13-slim bash
docker exec d05-first python --version
docker stop d05-first
docker ps -a --filter "name=d05-first"
docker start d05-first
docker ps --filter "name=d05-first"
docker stop d05-first
docker rm d05-first
docker image ls python
docker run --rm --gpus all python:3.13-slim nvidia-smi
```

---

*2교시 · 컨테이너에서 코딩*

`[PC]`
```
python lab.py dev gpu
docker exec -it day05-dev-gpu bash
```

`[컨테이너]`
```
python -m pip install -r requirements-dev.txt
python -m pip check
```

`[컨테이너]` 마지막 PY까지 한 번에
```
cat > check_dev.py <<'PY'
import sys
import cv2
import numpy as np
import pandas as pd
import langchain, langgraph
from fastapi import FastAPI
image = np.zeros((2, 3, 3), dtype=np.uint8)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
app = FastAPI()
print(sys.version.split()[0])
print(gray.shape, pd.DataFrame({"x": [1, 2]}).shape)
print(type(app).__name__)
PY
python check_dev.py
exit
```

`[PC]`
```
docker stop day05-dev-gpu
docker rm day05-dev-gpu
test -f lab-dev/check_dev.py && echo OK
```

---

*3교시 · GPU 이미지와 DB*

`[PC]`
```
python lab.py init gpu s07
python lab.py build
python lab.py db
python lab.py ps
python lab.py seed
python lab.py shell
```

`[컨테이너]`
```
python -m pip check
python -c "from app.main import create_app; print(sorted(create_app().openapi()['paths']))"
python -c "import torch; print(torch.tensor([3],device='cuda:0')*2)"
exit
```

`[PC]`
```
python lab.py models
python lab.py index
python lab.py reader
python lab.py verify-db
python lab.py probe
```

---

*4교시 · 노트북을 서버로* (A·B 역할 바꿔 한 번씩)

`[A · PC]` 서버 켜기
```
ipconfig.exe
read -r -p '내 IPv4 > ' ip
python lab.py tls "$ip"
python lab.py serve
python lab.py ps
python lab.py share
mkdir -p peers
cp outputs/s07-gpu.crt peers/
python lab.py token
python lab.py peer
```
A → B: `outputs/s07-gpu.crt` 파일, IP, 서비스 ID, app_id, 토큰(비공개) 전달

`[B · PC]` 받은 .crt를 `peers/`에 넣고
```
read -r -p '짝 IPv4 > ' target
python -c 'import socket, sys; socket.create_connection((sys.argv[1], 18080), timeout=5).close(); print("TCP OK")' "$target"
python lab.py peer
```

(유료 질의 승인 시에만) `[A]` `python lab.py paid-on` → `[B]` `python lab.py ask` → `[A]` `python lab.py paid-off`

`[A · PC]` 마무리
```
python lab.py recreate
python lab.py peer
python lab.py export
sha256sum transfer/day05.zip
python lab.py down
```

---

*5교시 · 보고서 앱* (`mentee/report-agent`)

`[PC]` 처음 한 번
```
cd /c/workspace/practice_assignment/20261224/mentee/report-agent
export PATH="/c/Program Files/PostgreSQL/18/bin:$PATH"
export PGCLIENTENCODING=UTF8
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m pip check
python prepare_model.py
createdb -h 127.0.0.1 -U postgres report_local
psql -X -h 127.0.0.1 -U postgres -d report_local -v ON_ERROR_STOP=1 -f sql/init_local.sql
python setup.py local
```

`[A · PC]` 서버 켜기 (방화벽: 짝 IP만 8000 허용)
```
read -r -p '내 IPv4 > ' LAN_IP
python -m uvicorn app.main:app --host "$LAN_IP" --port 8000 --env-file .env.local
```

B: 브라우저 `http://A의IP:8000/` → 예시 채우기 → 제목 `LOCAL-07-01`, 별칭 `peer07` → 저장

`[A · PC]` 새 탭에서 짝의 글 확인
```
export PATH="/c/Program Files/PostgreSQL/18/bin:$PATH"
psql -X -h 127.0.0.1 -U postgres -d report_local -c "SELECT count(*) FROM report_read_view;"
psql -X -h 127.0.0.1 -U postgres -d report_local -c "SELECT v.report_id, v.title, v.author, v.index_status, (e.report_id IS NOT NULL) AS has_vector FROM report_read_view v LEFT JOIN report_embeddings e ON e.report_id = v.report_id WHERE v.title = 'LOCAL-08-01';"
```
서버 창은 Ctrl+C로 종료

---

*6교시 · Docker로 이전하고 넘기기* (`mentee/report-agent`)

`[A · PC]` 백업하고 Docker DB에 복원
```
export PATH="/c/Program Files/PostgreSQL/18/bin:$PATH"
mkdir -p backups
pg_dump -h 127.0.0.1 -U postgres -d report_local -Fc -f backups/local.dump
python setup.py docker
docker compose build web
docker compose up -d --wait db
docker compose exec -T db pg_restore -U postgres -d report_docker --no-owner --no-privileges --single-transaction < backups/local.dump
docker compose exec -T db psql -X -U postgres -d report_docker -v ON_ERROR_STOP=1 < sql/grants.sql
docker compose up -d web
docker compose ps
```

B: 브라우저 `http://A의IP:8080/` → 제목 `DOCKER-07-02`, 별칭 `peer07` → 저장

`[A · PC]` 재생성 확인 → ZIP 만들기 → 끄기
```
docker compose exec -T db psql -X -U postgres -d report_docker -c "SELECT report_id, title, author FROM report_read_view WHERE title IN ('LOCAL-08-01','DOCKER-08-02');"
docker compose up -d --force-recreate --wait db web
docker compose exec -T db psql -X -U postgres -d report_docker -c "SELECT report_id, title, author FROM report_read_view WHERE title IN ('LOCAL-08-01','DOCKER-08-02');"
python pack.py s07 v1
docker compose down
```
A → B: `out/ReportAgent-s07-v1.zip`, 해시 전달

`[B · PC]` 받은 ZIP 실행
```
cd ~/Downloads
sha256sum ReportAgent-s08-v1.zip
mkdir -p /c/workspace/received
unzip ReportAgent-s08-v1.zip -d /c/workspace/received
cd /c/workspace/received/ReportAgent-s08-v1
bash start.sh
```

B: 브라우저 `http://127.0.0.1:18081/` → 제목 `HANDOFF-07-03`, 별칭 `peer07` → 저장

`[B · PC]`
```
bash stop.sh && bash start.sh
docker compose exec -T db psql -X -U postgres -d report_docker -c "SELECT title, count(*) FROM report_read_view WHERE title IN ('SAMPLE-01','HANDOFF-07-03') GROUP BY title;"
bash stop.sh
```

---

*7교시 · 내 서비스를 Docker로* (`mentee/daily` 예시)

`[PC]` `Dockerfile.practice`를 복사해 TODO 2곳 작성
```
cd /c/workspace/practice_assignment/20261224/mentee/daily
cp Dockerfile.practice Dockerfile
```

정답 Dockerfile (`mentor/daily-solution/Dockerfile`과 비교)
```
FROM python:3.13-slim
WORKDIR /srv
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY app/ app/
COPY frontend/ frontend/
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`[A · PC]` (방화벽: 짝 IP만 8090 허용)
```
read -r -p '내 IPv4 > ' LAN_IP
docker build -t daily-app:v1 .
docker run -d --name daily-web -p "${LAN_IP:?}:8090:8000" daily-app:v1
docker logs --tail 30 daily-web
python pack.py s07 v1
```

---

*8교시 · 짝 검증과 인계*

B: 브라우저 `http://A의IP:8090/` → `봄 여름 봄` 입력

`[A · PC]`
```
docker logs --tail 30 daily-web
docker stop daily-web
```
A → B: `out/Daily-s07-v1.zip`, 해시 전달

`[B · PC]`
```
cd ~/Downloads
sha256sum Daily-s08-v1.zip
mkdir -p /c/workspace/received
unzip Daily-s08-v1.zip -d /c/workspace/received
cd /c/workspace/received/Daily-s08-v1
bash start.sh
```

B: 브라우저 `http://127.0.0.1:18090/` → `가을 겨울 가을` 입력

`[B · PC]`
```
docker compose logs --tail 20 web
bash stop.sh
```

---

*제출과 종료*

제출: B가 실행한 ZIP + `mentee/forms/03_서비스_배포_및_운영_명세서`
종료: 받은 폴더마다 `bash stop.sh`, 방화벽 임시 허용 해제

*막히면* `[PC]`
```
docker compose ps -a
docker compose logs --tail 25
```

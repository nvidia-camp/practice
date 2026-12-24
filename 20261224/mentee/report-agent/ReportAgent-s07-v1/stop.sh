#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset COMPOSE_ENV_FILES COMPOSE_DISABLE_ENV_FILE COMPOSE_FILE COMPOSE_PROJECT_NAME COMPOSE_PROFILES POSTGRES_PASSWORD APP_PASSWORD
[[ -f manifest.sha256 ]] || { echo '실제 수신 폴더에서 실행하세요.'; exit 1; }
[[ -f .env ]] || { echo '처음 받은 폴더에서 실행하세요.'; exit 1; }
docker compose down
docker compose ps -a
echo '종료 완료. 같은 폴더에서 bash start.sh로 재실행합니다.'

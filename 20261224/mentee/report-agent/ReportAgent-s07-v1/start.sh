#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
die(){ printf '중지: %s\n' "$*" >&2; exit 1; }
trap 'echo "실패한 줄 $LINENO. README.md의 문제 해결과 docker compose logs --tail 30을 확인하세요." >&2' ERR
unset COMPOSE_ENV_FILES COMPOSE_DISABLE_ENV_FILE COMPOSE_FILE COMPOSE_PROJECT_NAME COMPOSE_PROFILES POSTGRES_PASSWORD APP_PASSWORD
project=handoff-s07-report-v1
port=18081
url="http://127.0.0.1:$port/"
for cmd in docker sha256sum curl awk df; do command -v "$cmd" >/dev/null || die "$cmd 가 필요합니다."; done
for f in images.tar images.txt manifest.sha256 compose.yaml; do [[ -s "$f" ]] || die "$f 누락. 개발용 원본 폴더 대신 A가 만든 out 아래 ZIP을 압축 해제하세요."; done
printf '1/4  파일 및 실행 환경 확인\n'
sha256sum -c manifest.sha256 >/dev/null || die '패키지 파일이 변경되었습니다. 원본 ZIP을 확인하세요.'
docker compose version >/dev/null || die 'Compose 플러그인을 확인하세요.'
platform=$(docker version --format '{{.Server.Os}}/{{.Server.Arch}}') || die 'Docker Desktop Linux 엔진을 실행하세요.'
free=$(df -Pk . | awk 'END {print $4}')
need=$(du -k images.tar | awk '{print $1}')
(( free > need )) || die '디스크 공간이 부족합니다. Docker Desktop 저장 공간도 확인하세요.'
[[ -z "$(docker ps -q --filter "label=com.docker.compose.project=$project")" ]] || die '같은 패키지가 이미 실행 중입니다. 기존 폴더에서 상태를 확인하세요.'
if (echo >/dev/tcp/127.0.0.1/"$port") 2>/dev/null; then die "$port 포트가 사용 중입니다. 기존 서비스의 소유자를 확인하세요."; fi
while read -r tag expected required; do
  [[ "$platform" == "$required" ]] || die "$required 이미지와 $platform 엔진의 환경을 맞추세요."
  id=$(docker image inspect --format '{{.Id}}' "$tag" 2>/dev/null || true)
  [[ -z "$id" || "$id" == "$expected" ]] || die "다른 버전의 $tag 가 있습니다. 새 버전으로 다시 받으세요."
done < images.txt
command -v openssl >/dev/null || die 'Git Bash의 openssl이 필요합니다.'
vol=$(docker volume ls -q --filter "label=com.docker.compose.project=$project")
if [[ ! -f .env ]]; then
  [[ -z "$vol" ]] || die '이전 볼륨이 있습니다. 기존 .env가 있는 원래 폴더를 사용하세요.'
  umask 077
  admin=$(openssl rand -hex 24)
  writer=$(openssl rand -hex 24)
  sed -e "s/CHANGE_ADMIN/$admin/" -e "s/CHANGE_WRITER/$writer/" .env.example > .env.new
  mv .env.new .env
fi
grep -Eq '^APP_PASSWORD=[0-9a-f]{48}$' .env && grep -Eq '^POSTGRES_PASSWORD=[0-9a-f]{48}$' .env || die '처음 생성된 .env를 확인하세요.'
docker compose config --quiet
printf '2/4  로컬 이미지 등록 및 ID 대조\n'
docker image load -i images.tar
while read -r tag expected required; do
  [[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$tag")" == "$expected $required" ]] || die "$tag 불일치"
done < images.txt
printf '3/4  컨테이너 준비\n'
docker compose up -d --no-build --pull never --wait --wait-timeout 180
docker compose ps
printf '4/4  실제 화면 확인\n'
curl --noproxy '*' -fsS --retry 8 --retry-delay 2 --retry-connrefused --max-time 8 "$url" >/dev/null
printf '준비 완료   %s\n종료 명령   bash stop.sh\n' "$url"

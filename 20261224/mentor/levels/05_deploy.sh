#!/usr/bin/env bash
# Day 05 · 배포 전에 두 가지 계획 비교하기
# project 폴더에서 bash ../levels/05_deploy.sh gpu s07 192.168.0.27 로 실행합니다.
# 이 연습에서는 --plan을 유지합니다. 실행용 deploy.sh는 편집하지 않습니다.
set -euo pipefail
cd -- "$(dirname -- "$0")/../project"
if [[ $# != 3 ]]; then
    echo '세 인수가 필요합니다. 예시  bash ../levels/05_deploy.sh gpu s07 192.168.0.27' >&2
    exit 2
fi
mode=$1
student=$2
address=$3

# 1. $0은 지금 실행하는 파일의 경로입니다. dirname으로 파일이 있는 levels를 구한 뒤
#    ../project로 이동하므로 Git Bash를 어디서 열어도 같은 deploy.sh를 사용합니다.
# 2. $#로 개수를 먼저 확인하면 필수 인수가 빠졌을 때 set -u가 중단하기 전에 사용법을 보여 줄 수 있습니다.
#    $1, $2, $3에 의미 있는 이름을 붙여 입력 순서를 읽기 쉽게 만듭니다.
# 3. 큰따옴표는 변수 하나를 인수 하나로 보존합니다. --plan은 마지막 인수로 고정합니다.
#    이 옵션은 deploy.sh가 직접 처리하므로 docker 명령 뒤에 붙이지 않습니다.
bash deploy.sh "$mode" "$student" "$address" --plan
# 4. 신규 GPU는 seed 후 models와 index를 실행하고, 신규 CPU는 백업을 restore합니다.
#    상태가 불완전하면 배포를 중단하는 이유는 기존 데이터를 잘못 초기화하지 않기 위해서입니다.

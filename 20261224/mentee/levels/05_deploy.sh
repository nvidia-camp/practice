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

# TODO 08-A. 아래 echo와 exit 두 줄을 지우고, 배포 계획을 출력하는 Bash 명령 한 줄로 교체하세요.
# 1. bash로 현재 폴더의 deploy.sh를 호출하세요.
# 2. 장치, 개인 번호, 주소 순으로 위의 세 변수를 사용하세요. 각 변수는 "$변수명"으로 감쌉니다.
# 3. 마지막 인수에 반드시 --plan을 붙이세요. 여기서 컨테이너를 실제로 띄우지 않습니다.
# 4. gpu와 cpu로 한 번씩 실행하고 빈 DB에 적용할 동사가 서로 다른 이유를 설명하세요.
echo 'TODO 08-A를 먼저 완성하세요. 실행하지 않았습니다.' >&2
exit 2

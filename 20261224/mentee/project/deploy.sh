#!/usr/bin/env bash
# Day 05 · Windows Git Bash에서 GPU, EC2 Ubuntu Bash에서 CPU 배포
# 1. 오류가 나거나 정의되지 않은 변수를 참조하면 다음 단계로 넘어가지 않습니다.
#    실행 위치를 이 파일이 있는 project로 고정합니다. 공백이 든 경로도 인용합니다.
set -Eeuo pipefail
export PYTHONUTF8=1
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if (( $# < 3 || $# > 4 )) || [[ $# == 4 && $4 != --plan ]]; then
    echo '사용법   bash deploy.sh gpu|cpu 개인번호 실제IPv4 [--plan]' >&2
    exit 2
fi
mode=$1
student=$2
ip=$3
step='Python 준비'
trap 'if (( BASH_SUBSHELL == 0 )); then echo "[STOP] $step 단계가 실패했습니다. 09번 안내에서 상태부터 확인하세요." >&2; fi' ERR

# 2. Windows의 py 실행기와 Ubuntu의 python3도 지원합니다.
#    인수 배열은 공백을 보존하고 -B는 __pycache__ 생성을 막습니다.
py=(python3)
if [[ ${OS:-} == Windows_NT || ${OSTYPE:-} == msys* ]]; then
    py=(python)
    if ! python -B -c 'import sys; sys.exit(sys.version_info < (3,10))' 2>/dev/null; then
        py=(py -3.13)
    fi
fi
guard() { "${py[@]}" -B scripts/deploy_guard.py "$1" "$mode" "$student" "$ip"; }
lab() {
    step=$1
    echo "[실행] lab.py $*"
    "${py[@]}" -B lab.py "$@"
}

# 3. --plan은 아래 실제 실행 경로에 들어가지 않습니다. Docker를 호출하지 않습니다.
if [[ ${4:-} == --plan ]]; then
    step='계획 확인'
    guard plan
    exit 0
fi

# 4. 최초 실행에만 암호와 토큰을 만듭니다. 실행 중이면 중단 없이 검증만 합니다.
step='사전 점검'
state=$(guard preflight)
case "$state" in
    new)     lab init "$mode" "$student" ;;
    resume)  echo '[재사용] 기존 .env 유지' ;;
    running) echo '[재사용] 실행 중인 Agent와 DB를 검증합니다.'
             lab verify-db
             step='HTTPS 검증'
             guard health
             exit 0 ;;
    *)       echo '[STOP] 사전 점검 결과를 확인하세요.' >&2; exit 1 ;;
esac

# 5. db 명령은 PostgreSQL이 healthy가 될 때까지 기다립니다.
#    새 DB만 채웁니다. GPU에서 만든 벡터까지 CPU로 복원하므로 오후에는 index를 생략합니다.
lab build
lab db
step='DB 상태 확인'
db_state=$(guard database)
case "$db_state" in
    empty)
        if [[ $mode == gpu ]]; then
            lab seed
            lab models
            lab index
        else
            lab restore
        fi
        lab reader
        lab verify-db
        if [[ $mode == cpu ]]; then lab models; fi
        ;;
    existing)
        echo '[재사용] 기존 DB를 검증합니다. seed, restore, index는 건너뜁니다.'
        lab verify-db
        lab models
        ;;
    *) echo '[STOP] DB 상태를 확인하세요.' >&2; exit 1 ;;
esac

# 6. 무료 검색 검사를 통과한 뒤 TLS를 준비합니다. 인증서가 있으면 새로 쓰지 않습니다.
#    serve가 반환돼도 API가 준비됐다고 단정하지 않고 실제 응답을 기다립니다.
lab probe
if [[ ! -f runtime/cert.pem ]]; then lab tls "$ip"; fi
lab serve
step='HTTPS 검증'
guard health

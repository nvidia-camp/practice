"""deploy.sh의 점검 도우미. 호스트 Python 3.10+ 표준 라이브러리만 사용합니다."""
import http.client
import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import ssl
import subprocess
import sys
import time
from contextlib import redirect_stdout

# scripts와 같은 프로젝트의 lab.py를 불러와 수동 명령과 같은 검사·Compose 이름을 씁니다.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lab
from lab import need

CERT = Path('runtime/cert.pem')
KEY = Path('runtime/key.pem')
ADDRESS = Path('outputs/ip.txt')
DEVICE = {'gpu': 'cuda:0', 'cpu': 'cpu'}


def plan(mode, sid, ip):
    print(f'[PLAN] {sid} · {ip} · 실행 순서만 표시합니다. Docker 호출과 파일 변경은 없습니다.')
    print('사전 점검 → .env가 없으면 init → build → db(healthy)')
    if mode == 'gpu':
        print('빈 DB → seed → models → index → reader → verify-db')
    else:
        print('전송본 verify 후 진행 · 빈 DB → restore → reader → verify-db → models')
    print('기존 DB → verify-db → models · 불완전한 DB라면 중단')
    print('probe → 인증서가 없으면 tls → serve → /healthz → /health')
    print('이미 실행 중 → verify-db → /healthz → /health · 재시작 없음')


def settings(mode, sid, ip):
    # .env를 셸에서 source하지 않습니다. 비밀값은 비교·검증하고 출력하지 않습니다.
    c = lab.config()
    lab.free_only()
    need(not c.get('OPENAI_API_KEY') and not c.get('LLM_MODEL'), '먼저 lab.py paid-off를 확인하세요.')
    expected = dict(MODE=mode, SERVICE_ID=sid, APP_ID=lab.current()['app_id'],
                    APP_PORT='8000', HOST_PORT='18080', DB_HOST='db')
    need(all(c.get(k) == v for k, v in expected.items()), '기존 .env의 ID·장치·앱·포트 설정 불일치')
    for k, length in [('LAB_TOKEN', 64), ('POSTGRES_PASSWORD', 48), ('READER_PASSWORD', 48)]:
        need(re.fullmatch('[0-9a-f]{%d}' % length, c.get(k, '')), '기존 .env의 인증 정보 확인 필요')
    if CERT.exists() or KEY.exists():
        need(CERT.is_file() and KEY.is_file() and ADDRESS.is_file(), '기존 TLS 파일 또는 IP 기록 누락')
        need(ADDRESS.read_text().strip() == ip, '기존 인증서 IP 불일치. 09번 안내를 확인하세요.')
        ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(CERT, KEY, password=lambda: b'')
    return c


def preflight(mode, sid, ip):
    if mode == 'cpu':
        need(sys.platform == 'linux' and os.getuid() == 1000, 'EC2의 ubuntu 사용자로 실행하세요.')
        lab.verify()  # CPU에서는 DB 백업·소스·모델 버전까지 오전 전송본과 대조
        lab.todo('06_cloud_device')
        lab.todo('07_db_action')
    else:
        need(os.name == 'nt', '로컬 GPU 실습은 Windows Git Bash에서 실행하세요.')
        need(not Path('manifest.json').exists(), '전송본은 EC2의 CPU 실습에서 사용하세요.')
    need(Path('origin.json').is_file(), '00번 안내에서 개인 소스를 먼저 가져오세요.')
    lab.current()
    for task in ('02_workdir', '03_local_device', '03_db_host', '04_container_port'):
        lab.todo(task)
    if lab.ENV.exists():
        settings(mode, sid, ip)

    # 동일 개인 번호로 새 폴더에서 실행하면 이전 프로젝트의 볼륨을 가리킬 수 있습니다.
    # Docker가 부여한 Compose 라벨과 실제 이름을 확인한 뒤에만 기존 DB를 연결합니다.
    project = 'd05-' + sid
    label = 'label=com.docker.compose.project=' + project
    lab.docker('compose', 'version', output=True)
    names = lab.docker('volume', 'ls', '-q', output=True).splitlines()
    volumes = lab.docker('volume', 'ls', '-q', '--filter', label, output=True).splitlines()
    for suffix in ('db_data', 'model_cache'):
        name = project + '_' + suffix
        need(name not in names or name in volumes, '같은 이름의 다른 볼륨 발견. 소유자를 확인하세요.')
    containers = lab.docker('ps', '-a', '--filter', label, '--format',
                            '{{.Label "com.docker.compose.service"}} {{.State}}', output=True).splitlines()
    has_db = project + '_db_data' in volumes
    if not lab.ENV.exists():
        need(not (volumes or containers or CERT.exists() or KEY.exists() or ADDRESS.exists()),
             '기존 자원이 있지만 .env가 없습니다. 암호를 재발급하지 않습니다.')
    if CERT.exists() or containers:
        need(has_db, '기존 서비스의 DB 볼륨이 없습니다. 새 DB를 만들지 않습니다.')
    if 'agent running' in containers:
        need(CERT.is_file() and 'db running' in containers, '기존 서비스의 DB·인증서를 확인하세요.')
        return 'running'
    need(not any(x.startswith('agent ') and x != 'agent exited' for x in containers),
         '기존 Agent가 전환 중입니다. lab.py ps로 확인하세요.')
    with socket.socket() as probe:
        probe.settimeout(2)
        need(probe.connect_ex(('127.0.0.1', 18080)) != 0, '이미 사용 중인 18080 포트를 확인하세요.')
    return 'resume' if lab.ENV.exists() else 'new'


def database():
    # 접속 오류를 빈 DB로 해석하지 않도록 psql의 실패와 조회 결과를 따로 처리합니다.
    count = lab.psql('-Atc', "SELECT count(*) FROM pg_class WHERE relnamespace='public'::regnamespace",
                     output=True)
    need(count.isdecimal(), 'DB 상태 확인 실패')
    if int(count):
        need(lab.CONTRACT.is_file(), '기존 DB에 대응하는 모델 계약이 없습니다. 09번 안내를 확인하세요.')
        return 'existing'
    need(not CERT.exists(), '기존 인증서가 있으나 DB가 비었습니다. 데이터 위치를 확인하세요.')
    return 'empty'

def get_json(path, ip, token=None):
    # 직접 연결하므로 환경의 프록시나 HTTP 리디렉션으로 토큰이 넘어가지 않습니다.
    context = ssl.create_default_context(cafile=str(CERT))
    conn = http.client.HTTPSConnection('127.0.0.1', 18080, timeout=10, context=context)
    try:
        conn.connect()
        need(('IP Address', ip) in conn.sock.getpeercert()['subjectAltName'], 'TLS 인증서의 IP 불일치')
        headers = {'X-Lab-Token': token} if token else {}
        conn.request('GET', path, headers=headers)
        response = conn.getresponse()
        need(response.status == 200, f'{path} HTTP {response.status}. 09번 안내를 확인하세요.')
        result = json.load(response)
        need(isinstance(result, dict), '예상과 다른 응답 형식')
        return result
    finally:
        conn.close()


def health(mode, sid, ip):
    c = settings(mode, sid, ip)
    # 서버 준비 시간만큼 제한적으로 재시도합니다. 인증·응답 오류는 즉시 중단합니다.
    deadline = time.monotonic() + 180
    while True:
        try:
            alive = get_json('/healthz', ip)
            need(alive.get('status') == 'alive' and alive.get('service_id') == sid
                 and alive.get('app_id') == c['APP_ID'] and alive.get('paid') is False,
                 '서비스 ID·앱·무료 모드 불일치. 토큰을 보내지 않습니다.')
            ready = get_json('/health', ip, c['LAB_TOKEN'])
            need(ready.get('device') == DEVICE[mode] and ready.get('eligible_vectors') == 180,
                 '장치 또는 검색 가능 벡터 수 불일치')
            return f'[PASS] {sid} | /healthz paid=false | /health device={DEVICE[mode]} eligible_vectors=180'
        except (ConnectionError, TimeoutError, http.client.IncompleteRead):
            need(time.monotonic() < deadline, 'HTTPS 응답 지연. lab.py ps와 logs를 확인하세요.')
            time.sleep(2)


def main(action, mode, student, ip):
    need(mode in DEVICE and re.fullmatch('[a-z0-9-]{2,20}', student), '장치와 개인 번호를 확인하세요.')
    addr = ipaddress.IPv4Address(ip)
    need(not (addr.is_unspecified or addr.is_loopback or addr.is_multicast or addr.is_reserved),
         '서비스를 제공할 실제 IPv4를 지정하세요.')
    sid = student + '-' + mode
    if action == 'plan':
        plan(mode, sid, ip)
        return
    # Bash가 $(...)로 받는 상태값에 Docker 명령 로그나 Windows의 CR 문자가 섞이지 않게 합니다.
    with redirect_stdout(sys.stderr):
        if action == 'preflight':
            result = preflight(mode, sid, ip)
        elif action == 'database':
            settings(mode, sid, ip)
            result = database()
        elif action == 'health':
            result = health(mode, sid, ip)
        else:
            raise SystemExit('지원하지 않는 검사')
    sys.stdout.reconfigure(newline='\n')
    print(result)


if __name__ == '__main__':
    try:
        main(*sys.argv[1:])
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f'Docker 명령 실패 (exit {exc.returncode}). 09번 안내를 확인하세요.')
    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as exc:
        raise SystemExit(f'입력·경로·TLS 및 연결 상태를 확인하세요. ({type(exc).__name__})')

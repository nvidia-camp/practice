"""기존 값을 자동으로 덮어쓰지 않는 개발용 설정 도구."""
from pathlib import Path
import secrets,ipaddress,sys
from getpass import getpass

base=Path(__file__).resolve().parent
if sys.argv[1:]==['local']:
    target=base/'.env.local'
    if target.exists():sys.exit('.env.local이 이미 있습니다. 필요한 경우 직접 편집하세요.')
    pw=getpass('d05_writer에 설정한 암호를 입력하세요 > ')
    if not pw:sys.exit('빈 암호는 사용할 수 없습니다.')
    if any(c in pw for c in ['\\',"'","$"]):sys.exit('이 수업에서는 영문, 숫자, - 또는 _ 로 구성한 암호를 사용하세요.')
    with target.open('x',encoding='utf8') as f:f.write((base/'.env.local.example').read_text().replace('CHANGE_ME',"'"+pw+"'"))
elif sys.argv[1:]==['docker']:
    target=base/'.env'
    if target.exists():sys.exit('.env가 이미 있습니다. 암호를 유지하고 LAN_IP만 확인하세요.')
    ip=ipaddress.IPv4Address(input('실습용 IPv4 (내 PC만 시험할 때 127.0.0.1) > ').strip())
    if not ip.is_private or ip.is_unspecified or ip.is_multicast:sys.exit('승인된 교육망 IPv4를 사용하세요.')
    with target.open('x',encoding='utf8') as f:
        f.write(f'LAN_IP={ip}\nPOSTGRES_PASSWORD={secrets.token_hex(24)}\nAPP_PASSWORD={secrets.token_hex(24)}\n')
else:sys.exit('python setup.py local 또는 python setup.py docker')
print(target.name,'준비 완료. 다른 사람에게 공유하지 마세요.')

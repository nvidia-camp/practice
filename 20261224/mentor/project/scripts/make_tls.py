"""실습 전용 자체 서명 인증서. 비밀키는 Host 밖으로 전달하지 않는다."""
import argparse, ipaddress, subprocess, os, hashlib, ssl
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('ip');a=p.parse_args()
address=ipaddress.IPv4Address(a.ip)
if address.is_unspecified or address.is_multicast:raise SystemExit('Use actual reachable host IPv4')
root=Path('/app/runtime');cert=root/'cert.pem';key=root/'key.pem'
if cert.exists() or key.exists():raise SystemExit('TLS files already exist. Stop agent, archive/remove only old TLS pair before reissue.')
os.umask(0o077)
subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-sha256','-days','2','-nodes',
    '-keyout',str(key),'-out',str(cert),'-subj','/CN=Day05-Lab',
    '-addext',f'subjectAltName=IP:{address},IP:127.0.0.1,DNS:localhost',
    '-addext','basicConstraints=critical,CA:FALSE','-addext','extendedKeyUsage=serverAuth'],check=True,
    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
key.chmod(0o600);cert.chmod(0o644)
der=ssl.PEM_cert_to_DER_cert(cert.read_text())
print('Public certificate SHA256:',hashlib.sha256(der).hexdigest())
print('Share cert.pem and verify fingerprint separately. Never share key.pem.')

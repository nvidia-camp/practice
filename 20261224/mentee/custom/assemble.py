"""신뢰할 수 있는 내 프로젝트의 실행 전용 Compose를 묶는다."""
from pathlib import Path
import hashlib, json, os, re, shutil, subprocess, zipfile
base=Path(__file__).resolve().parent
src=base/'release'
def text(f):return f.read_text(encoding='utf-8-sig')
def put(f,s):f.write_bytes((s.strip()+'\n').encode('utf-8'))
def check(ok,reason):
    if not ok:raise SystemExit(reason)
def docker(*args):
    return subprocess.check_output(['docker',*args],cwd=src,encoding='utf8',
        env={k:v for k,v in os.environ.items() if not k.startswith('COMPOSE_')}).strip()
def hashfile(f):
    with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
check(not (src/'.env').exists(),'release는 개발용 .env와 분리하세요.')
for line in text(src/'.env.example').splitlines():
    if line and not line.startswith('#'):
        check(re.fullmatch(r'[A-Z][A-Z0-9_]*=GENERATE_HEX',line) and not line.startswith(('DOCKER','COMPOSE','PATH=','HOME=','SHELL=','BASH','ENV=')),'앱 전용 변수만 사용하세요.')
cfg=json.loads(docker('compose','--env-file','.env.example','-f','compose.yaml','config','--format','json'))
name=cfg['name']
check(re.fullmatch('handoff-s[0-9]{2,3}-custom-v[0-9]+',name),'프로젝트 이름 오류')
tags=set()
ports=[]
for key,svc in cfg['services'].items():
    check('image' in svc and not any(svc.get(k) for k in ['build','privileged','network_mode','profiles','devices','env_file']),'독립 실행용 image와 안전한 범위만 사용하세요.')
    for v in svc.get('volumes',[]):
        if v['type']=='bind':
            check(Path(v['source']).resolve().is_relative_to(src.resolve()) and v.get('read_only'),'패키지 내부의 읽기 전용 파일만 연결하세요.')
    ports.extend(svc.get('ports',[]))
    tags.add(svc['image'])
check(len(ports)==1 and str(ports[0]['published'])=='18090' and ports[0].get('host_ip')=='127.0.0.1','웹 18090 하나만 로컬에 공개하세요.')
files=['compose.yaml','README.md','.env.example']
for line in text(base/'include.txt').splitlines():
    f=line.strip()
    if not f or f.startswith('#'):continue
    p=(src/f).resolve()
    check(p.is_relative_to(src.resolve()) and p.is_file() and not Path(f).is_absolute() and '..' not in Path(f).parts and not re.search(r'(^|[\\/])\.env|\.(?:pem|key|dump|bak|tar|zip)$',f,re.I),'허용할 수 없는 파일 경로입니다.')
    files.append(p.relative_to(src.resolve()).as_posix())
infos=[]
for tag in sorted(tags):
    info=docker('image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',tag)
    infos.append(tag+' '+info)
out=base/'out'/name
check(not out.exists() and not out.with_suffix('.zip').exists(),'새 버전으로 올리세요.')
out.mkdir(parents=True)
for f in files:
    (out/f).parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(src/f,out/f)
for s in ['start.sh','stop.sh']:
    put(out/s,text(base/s).replace('@project@',name))
put(out/'images.txt','\n'.join(infos))
docker('image','save','-o',str(out/'images.tar'),*sorted(tags))
items=sorted(f for f in out.rglob('*') if f.is_file())
put(out/'manifest.sha256','\n'.join(hashfile(f)+'  '+f.relative_to(out).as_posix() for f in items))
dest=out.with_suffix('.zip')
with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_STORED) as z:
    for f in items+[out/'manifest.sha256']:
        z.write(f,f.relative_to(out.parent).as_posix())
print(dest,hashfile(dest))

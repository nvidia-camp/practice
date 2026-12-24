"""A 전용. 현재 컨테이너가 실제로 사용한 이미지와 허용한 파일만 전달한다."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import re,sys,os,shutil,subprocess,hashlib,argparse
root=Path(__file__).resolve().parent
report=(root/'ReportAgent-s07-v1').is_dir()
kind='ReportAgent' if report else 'Daily'
tpl=root/(kind+'-s07-v1')
parser=argparse.ArgumentParser(description='실행 중인 서비스의 검증된 버전을 내보냅니다.')
parser.add_argument('student',help='예: s07')
parser.add_argument('version',help='예: v1')
parser.add_argument('--container',default='daily-web',help='단일 웹 앱에 사용한 컨테이너 이름')
parser.add_argument('--manual',action='store_true',help='강의의 수동 save로 만든 s07-v1/images.tar 사용')
args=parser.parse_args()
sid,ver=args.student,args.version
if not re.fullmatch(r's[0-9]{2,3}',sid) or not re.fullmatch(r'v[0-9]{1,3}',ver):
    sys.exit('예시 명령: python pack.py s07 v1')
if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',args.container):sys.exit('컨테이너 이름을 확인하세요.')
name=f'{kind}-{sid}-{ver}'
dest=root/'out'/name
target=dest.with_suffix('.zip')
if dest.exists() or target.exists():sys.exit('이미 있는 배포 폴더입니다. 기존 작업을 보관하고 새 버전을 사용하세요.')
def docker(*a):
    return subprocess.check_output(['docker',*a],cwd=root,text=True,encoding='utf-8').strip()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,text):p.write_bytes((text.strip()+'\n').encode('utf8'))
def personalize(t):
    return t.replace('s07',sid).replace('-v1','-'+ver).replace(':v1',':'+ver)
items=[]
if report:
    from prepare_model import FILES,valid
    for rel,digest in FILES.items():
        if not valid(root/'models'/Path(rel).name,digest):sys.exit('python prepare_model.py 를 먼저 실행하세요.')
for service in (['web','db'] if report else ['daily']):
    cid=docker('compose','ps','-q',service) if report else args.container
    if not cid or '\n' in cid:sys.exit('서비스 하나를 실행해 확인하세요: '+service)
    iid,running=docker('container','inspect','--format','{{.Image}} {{.State.Running}}',cid).split()
    if running!='true':sys.exit('중지된 서비스입니다: '+service)
    tag=f'd05-{sid}/{service}:'+('pg18-' if service=='db' else '')+ver
    platform=docker('image','inspect','--format','{{.Os}}/{{.Architecture}}',iid)
    previous=subprocess.run(['docker','image','inspect','--format','{{.Id}}',tag],capture_output=True,text=True)
    if previous.returncode==0 and previous.stdout.strip()!=iid:sys.exit('다른 이미지가 이 태그를 사용 중입니다. 버전을 올리세요: '+tag)
    if args.manual and (sid!='s07' or ver!='v1' or previous.returncode!=0):sys.exit('수동 모드는 s07 v1 태그를 먼저 지정하세요.')
    items.append((tag,iid,platform))
if len(set(row[2] for row in items))!=1:sys.exit('모든 이미지의 실행 플랫폼이 같아야 합니다.')
if args.manual and not (tpl/'images.tar').is_file():sys.exit('수동으로 저장한 images.tar가 없습니다.')
dest.mkdir(parents=True)
for file in ['compose.yaml','start.sh','stop.sh','README.md']:
    t=personalize((tpl/file).read_text(encoding='utf-8-sig'))
    put(dest/file,t)
if report:
    shutil.copyfile(tpl/'.env.example',dest/'.env.example')
    for sub,files in [('database',['00_writer.sql','10_schema.sql','20_sample.sql','30_grants.sql']),('models',['model.onnx','tokenizer.json','NOTICE.txt'])]:
        (dest/sub).mkdir()
        for f in files:shutil.copyfile((tpl if sub=='database' else root)/sub/f,dest/sub/f)
for tag,iid,platform in items:
    print(tag,iid,platform,flush=True)
    if not args.manual:docker('image','tag',iid,tag)
if args.manual:
    shutil.copyfile(tpl/'images.tar',dest/'images.tar')
else:
    docker('image','save','-o',str(dest/'images.tar'),*[i[0] for i in items])
info='\n'.join(' '.join(i) for i in items)
put(dest/'images.txt',info)
readme=dest/'README.md'
put(readme,readme.read_text(encoding='utf8')+'\n## 이미지 대조표\n\n```text\n'+info+'\n```\n')
files=sorted(f for f in dest.rglob('*') if f.is_file())
put(dest/'manifest.sha256','\n'.join(f'{sha(f)}  {f.relative_to(dest).as_posix()}' for f in files))
subprocess.run(['docker','compose',*(['--env-file','.env.example'] if report else []),'config','--quiet'],check=True,cwd=dest)
with ZipFile(target,'x',compression=ZIP_DEFLATED,compresslevel=2) as z:
    for f in files+[dest/'manifest.sha256']:
        z.write(f,name+'/'+f.relative_to(dest).as_posix(),compress_type=ZIP_STORED if f.name=='images.tar' else ZIP_DEFLATED)
digest=sha(target)
put(target.with_suffix('.zip.sha256'),digest+'  '+target.name)
print('전달할 파일',target)
print('별도로 알려 줄 SHA-256',digest)

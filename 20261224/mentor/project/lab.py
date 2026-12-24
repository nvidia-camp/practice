"""Day05 실습 도우미. 각 명령은 project 폴더에서 실행합니다. python lab.py help"""
import json, os, sys, secrets, re, hashlib, ssl, ipaddress, subprocess, getpass, zipfile
from pathlib import Path
from import_day30 import current, check_secret
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
ENV=ROOT/'.env'
CONTRACT=Path('runtime/model_contract.json')
DUMP=Path('transfer/reports.dump')
TASK=Path('tasks.json')
DB='report_agent_lab'
def stop(msg):raise SystemExit(msg)
def need(cond,msg):
    if not cond:stop(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def todo(name):
    v=json.loads(TASK.read_text(encoding='utf-8-sig')).get(name)
    required={'02_workdir':'/workspace','03_local_device':'cuda:0','03_db_host':'db',
              '04_container_port':'8000','06_cloud_device':'cpu','07_db_action':'restore','08_api':'/api/v1/agent/ask'}
    need(v==required[name], f'{name} 값 확인 → 해당 교시 안내와 Compose 파일을 다시 읽으세요. 문자열로 입력하세요.')
    return v
def config():
    need(ENV.is_file(),'먼저 init 명령을 실행하세요.')
    return dict(line.split('=',1) for line in ENV.read_text(encoding='utf8').splitlines() if line and '=' in line)
def write(values):
    tmp=ROOT/'.env.new'
    with os.fdopen(os.open(tmp,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'w',encoding='utf8',newline='\n') as f:
        for key,value in values.items():f.write(key+'='+str(value)+'\n')
    tmp.replace(ENV)
def init(mode,mentee):
    need(mode in ['gpu','cpu'] and re.fullmatch('[a-z0-9-]{2,20}',mentee),'예시: init gpu s07 또는 init cpu s07')
    need(not ENV.exists(),'.env가 이미 있습니다. 재발급하면 DB 접속 정보가 달라집니다.')
    info=current()
    if mode=='cpu':
        need(verify(), '오전 파일 검증 실패')
        todo('06_cloud_device');todo('07_db_action')
    else:todo('03_local_device')
    for d in ['runtime','outputs','transfer']:Path(d).mkdir(exist_ok=True)
    if mode=='cpu' and os.name!='nt':
        need(os.getuid()==1000,'Ubuntu 기본 ubuntu 사용자(uid 1000)로 실행하세요. sudo python3 금지.')
    write(dict(MODE=mode,DB_HOST=todo('03_db_host'),APP_PORT=todo('04_container_port'),
         SERVICE_ID=mentee+'-'+mode,APP_ID=info['app_id'],POSTGRES_PASSWORD=secrets.token_hex(24),
         READER_PASSWORD=secrets.token_hex(24),LAB_TOKEN=secrets.token_hex(32),LLM_MODEL='',OPENAI_API_KEY='',
         LAB_ALLOW_PAID='false',LAB_MAX_PAID_REQUESTS=1,MAX_MODEL_CALLS=14,HOST_PORT=18080))
    print('설정 완료',mentee+'-'+mode,'· 유료 호출 OFF · 새 비밀값은 .env에만 기록됨')
def docker(*args,output=False,stream=None,source=None):
    # EC2에서만 sudo docker를 사용하고 프로젝트 파일은 ubuntu 소유로 유지합니다.
    cmd=([] if os.name=='nt' or os.geteuid()==0 else ['sudo'])+['docker',*args]
    env=dict(os.environ)
    for k in set(config() if ENV.exists() else {})|{'COMPOSE_FILE','COMPOSE_PROFILES','COMPOSE_PROJECT_NAME'}:
        env.pop(k,None)
    print('+',' '.join(cmd),flush=True)
    r=subprocess.run(cmd,check=True,env=env,stdout=subprocess.PIPE if output else stream,stdin=source)
    if output:return r.stdout.decode('utf8').strip()
def dc(*args,**kw):
    c=config();mode=c['MODE']
    need(mode in ('cpu','gpu'),'MODE 오류')
    return docker('compose','--env-file','.env','-p','d05-'+c['SERVICE_ID'],'-f','compose.yaml','-f','compose.'+mode+'.yaml',*args,**kw)
def job(script,*args):
    dc('run','--rm','--no-deps','-T','setup',script,*args)
def psql(*args,**kw):
    return dc('exec','-T','db','psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d',DB,*args,**kw)
def empty_db():
    state=psql('-Atc',"SELECT count(*) FROM pg_tables WHERE schemaname='public'",output=True)
    need(state=='0','DB에 테이블이 있습니다. 초기화·복원 중단. 09번 문서를 보세요.')
def checkdb():
    job('scripts/verify_db.py')
def free_only():
    need(config()['LAB_ALLOW_PAID']=='false','먼저 paid-off로 유료 호출을 끄세요.')
def run_agent():
    c=config()
    need(current()['app_id']==c['APP_ID'],'배포 소스가 달라졌습니다.')
    need(all(Path('runtime',name).is_file() for name in ['cert.pem','key.pem','model_contract.json']),'모델·TLS 준비를 확인하세요.')
    dc('up','-d','--no-deps','--force-recreate','agent')
def toggle(on):
    c=config()
    # 키는 터미널에 보이지 않도록 읽고 실습 후에는 즉시 비웁니다.
    if on:
        free_only()
        need(input('1회 요청에서 LLM이 여러 번 호출될 수 있습니다. 멘토·소유자 비용 승인 시 YES: ')=='YES','취소')
        model=input('11/27에 정상 사용한 모델 ID: ').strip()
        key=getpass.getpass('본인 API 키 (화면에 표시되지 않음): ').strip()
        need(re.fullmatch(r'[\w:./-]{2,160}',model) and re.fullmatch(r'[\w.-]{12,512}',key),'모델 또는 키 형식 확인')
        c.update(OPENAI_API_KEY=key,LLM_MODEL=model,LAB_ALLOW_PAID='true')
    else:
        c.update(OPENAI_API_KEY='',LLM_MODEL='',LAB_ALLOW_PAID='false')
    write(c)
    try:run_agent()
    except BaseException:
        if on:
            c.update(OPENAI_API_KEY='',LLM_MODEL='',LAB_ALLOW_PAID='false');write(c)
        print('재생성 실패. 기존 컨테이너의 상태를 확인하고 stop을 실행하세요.');raise
    print('유료 요청 1회 허용' if on else '유료 요청 OFF · 키 제거')
def manifest_files():
    # 지정한 텍스트 파일과 수업용 DB 백업만 전달합니다. 개인 원본과 .env는 제외합니다.
    names=['deploy.sh','Dockerfile','.dockerignore','.gitignore','origin.json','lab.py','import_day30.py',
           'requirements.txt','requirements-dev.txt','deployment_support.py','serve.py','compose.yaml',
           'compose.gpu.yaml','compose.cpu.yaml','runtime/model_contract.json','transfer/reports.dump']
    for root in ('app','bootstrap','scripts','sql','examples','adapters'):
        names.extend(p.as_posix() for p in Path(root).rglob('*') if p.is_file() and
                     p.suffix in ('.py','.sql','.sh','.txt') and '__pycache__' not in p.parts)
    return sorted(names)
def package():
    info=current()
    path=Path('transfer/day05.zip')
    need(not path.exists(),'기존 day05.zip 보호. 이전 파일을 다른 이름으로 별도 보관하세요.')
    with DUMP.open('rb') as f: header=f.read(5)
    need(header==b'PGDMP','pg_dump 형식 오류')
    names=manifest_files()
    checks={}
    for n in names:
        p=Path(n)
        need(not p.is_symlink() and p.resolve().is_relative_to(ROOT),'외부 링크 제외 필요')
        data=p.read_bytes()
        if p!=DUMP:check_secret(data,n)
        checks[n]=sha(data)
    # 오후 입력란을 검사한 뒤 ZIP을 생성해 오류가 났을 때 불완전한 ZIP을 남기지 않습니다.
    tasks=json.loads(TASK.read_text(encoding='utf-8-sig'))
    need(set(tasks)=={'02_workdir','03_local_device','03_db_host','04_container_port','06_cloud_device','07_db_action','08_api'},'설정 키를 확인하세요.')
    for i,name in enumerate(['06_cloud_device','07_db_action','08_api'],5):
        if tasks[name] != 'TODO'+str(i):todo(name)
    with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
        for n in names:z.write(n,'project/'+n)
        # 멘티가 오후에 직접 수정할 설정은 실행 코드 및 백업 해시와 분리합니다.
        z.writestr('project/tasks.json',json.dumps(tasks,indent=2))
        z.writestr('project/manifest.json',json.dumps(checks,indent=2))
    print('APP_ID',info['app_id'],'\nZIP SHA256',sha(path.read_bytes()),'\n파일',path)
def verify():
    m=json.loads(Path('manifest.json').read_text(encoding='utf8'))
    # tasks.json만 개인 설정용입니다. 다른 전송 파일은 그대로 유지합니다.
    need(sorted(m)==manifest_files(),'전송 파일 목록 불일치')
    for n,h in m.items():
        need(sha(Path(n).read_bytes())==h,'변경된 파일: '+n)
    print('SHA-256 OK',len(m),'files · APP_ID',current()['app_id'])
    return True
def dev(mode):
    wd=todo('02_workdir')
    need(mode in ['gpu','cpu'],'dev gpu 또는 dev cpu')
    if mode=='cpu':todo('06_cloud_device')
    folder=ROOT/'lab-dev';folder.mkdir(exist_ok=True)
    for name in ['requirements-dev.txt','examples/check_dev.py']:
        (folder/Path(name).name.replace('check_dev.py','example.py')).write_bytes(Path(name).read_bytes())
    name='day05-dev-'+mode
    opts=['--gpus','all'] if mode=='gpu' else []
    if os.name!='nt':opts+=['--user',f'{os.getuid()}:{os.getgid()}','-e','HOME=/tmp/day05']
    docker('run','-dit','--name',name,*opts,'--mount',f'type=bind,source={folder},target={wd}','-w',wd,'python:3.13-slim','bash')
    print(name,'· 이제 안내서의 docker exec로 들어가세요.')
def share():
    c=config();ip=Path('outputs/ip.txt').read_text().strip()
    cert=Path('runtime/cert.pem').read_bytes()
    fp=sha(ssl.PEM_cert_to_DER_cert(cert.decode('ascii')))
    out=Path('outputs')/(c['SERVICE_ID']+'.crt')
    out.write_bytes(cert)
    print('공개 인증서',out,'\nSHA256',fp,'\nIPv4',ip,'\nSERVICE_ID',c['SERVICE_ID'],'\nAPP_ID',c['APP_ID'])
def peer(ask):
    address=str(ipaddress.IPv4Address(input('대상 IPv4: ').strip()))
    sid=input('SERVICE_ID (예 s07-gpu): ').strip()
    need(re.fullmatch(r'[a-z0-9-]+-(cpu|gpu)',sid),'서비스 식별자 형식 확인')
    if ask and sid.endswith('-cpu'):todo('08_api')
    cert=Path('peers')/(sid+'.crt')
    need(cert.is_file(),f'공개 인증서를 {cert}에 저장하세요.')
    fp=input('별도 대조한 SHA256: ').strip()
    ident=input('대상 APP_ID: ').strip()
    command=[sys.executable,'scripts/peer_check.py','--url','https://'+address+':18080','--ca',str(cert),
             '--fingerprint',fp,'--service',sid,'--app-id',ident,'--device','cpu' if sid.endswith('-cpu') else 'cuda:0']
    if ask:command.append('--ask')
    subprocess.run(command,check=True)
def main(action,*args):
    if action=='help':
        print('일괄 배포 예시 · bash deploy.sh gpu s07 192.168.0.27 --plan / bash deploy.sh cpu s07 203.0.113.27 --plan')
        print('실행 전 08번 안내 참고 · 본인 번호와 실제 IPv4로 교체한 뒤 --plan을 빼면 배포합니다.')
        print('import_day30.py → dev → init → build → db → seed/restore → models → index(GPU) → reader → verify-db → tls → serve → share → peer')
        print('기타 · ps logs stats stop restart recreate down export verify paid-on paid-off ask token identity check check-client shell probe')
    elif action=='check':
        print('전체 7개 설정을 한곳에 모두 작성한 경우에만 검사합니다. 분리 실습에서는 PC check-client를 사용하세요.')
        for key in ['02_workdir','03_local_device','03_db_host','04_container_port','06_cloud_device','07_db_action','08_api']:todo(key)
        print('7개 실습 설정 확인 완료')
    elif action=='check-client':
        todo('08_api');print('질문 경로 OK · 네트워크 요청 없음')
    elif action=='dev':dev(*args)
    elif action=='init':init(*args)
    elif action=='identity':print(json.dumps(current(),indent=2))
    elif action=='verify':verify()
    elif action=='build':
        free_only();current()
        dc('config','--quiet');dc('build','agent');job('scripts/check_environment.py')
    elif action=='db':dc('up','-d','--wait','--wait-timeout','120','db')
    elif action=='seed':
        need(config()['MODE']=='gpu','오전 GPU 전용입니다.');empty_db()
        psql('-f','/sql/schema.sql','-f','/sql/seed.sql')
        psql('-c',"SELECT index_status,count(*) FROM reports GROUP BY index_status")
    elif action=='models':
        if config()['MODE']=='cpu':need(CONTRACT.exists(),'오전 모델 정보가 필요합니다.')
        job('scripts/prepare_models.py')
    elif action=='index':
        need(config()['MODE']=='gpu' and CONTRACT.exists(),'오전 모델 준비 후 진행하세요.')
        job('bootstrap/scripts/index_overviews.py')
    elif action=='reader':job('scripts/init_reader.py')
    elif action=='verify-db':checkdb()
    elif action=='tls':
        ip=str(ipaddress.IPv4Address(args[0]))
        job('scripts/make_tls.py',ip);Path('outputs/ip.txt').write_text(ip);share()
    elif action=='serve':
        free_only();checkdb();run_agent()
    elif action=='share':share()
    elif action=='token':
        need(input('화면 공유를 중지한 경우에만 SHOW 입력: ')=='SHOW','취소')
        print(config()['LAB_TOKEN'])
    elif action in ('peer','ask'):peer(action=='ask')
    elif action in ('paid-on','paid-off'):toggle(action=='paid-on')
    elif action=='export':
        free_only();need(config()['MODE']=='gpu','오전 전용')
        for k in ['02_workdir','03_local_device','03_db_host','04_container_port']:todo(k)
        checkdb()
        need(not Path('transfer/day05.zip').exists(),'기존 전송본 보호. 이전 ZIP부터 다른 이름으로 보관하세요.')
        with DUMP.with_suffix('.partial').open('wb') as f:
            dc('exec','-T','db','pg_dump','-U','postgres','-Fc','--no-owner','--no-acl',DB,stream=f)
        DUMP.with_suffix('.partial').replace(DUMP)
        package()
    elif action=='restore':
        need(config()['MODE']=='cpu' and todo('07_db_action')=='restore','오후 CPU 전용')
        verify();empty_db()
        with DUMP.open('rb') as f:
            dc('exec','-T','db','pg_restore','-U','postgres','--exit-on-error','--single-transaction','--no-owner','--no-acl','-d',DB,source=f)
    elif action=='shell':
        free_only()
        dc('run','--rm','--no-deps','--entrypoint','bash','-v',str(ROOT/'app')+':/app/app:ro','agent')
    elif action=='probe':
        free_only()
        dc('run','--rm','-T','--no-deps','--entrypoint','python','agent','scripts/probe.py')
    elif action=='ps':dc('ps','-a')
    elif action=='logs':dc('logs','--tail','60','agent','db')
    elif action=='stats':dc('stats','--no-stream')
    elif action=='stop':dc('stop','agent')
    elif action=='restart':free_only();dc('restart','agent')
    elif action=='recreate':
        free_only();checkdb();dc('down');main('db');main('serve')
    elif action=='down':free_only();dc('down')
    else:stop('알 수 없는 명령. lab.py help를 확인하세요.')
if __name__=='__main__':
    try:main(*(sys.argv[1:] or ['help']))
    except subprocess.CalledProcessError as e:stop(f'명령 실패 (exit {e.returncode}). 다음 단계로 넘어가지 말고 09번 안내를 확인하세요.')
    except (OSError,ValueError,TypeError,IndexError,KeyError) as e:stop('입력·경로·파일 형식 확인: '+str(e))


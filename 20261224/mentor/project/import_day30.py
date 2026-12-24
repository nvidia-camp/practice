"""11/27 완성 프로젝트의 app/만 복사합니다. 소스 코드를 실행하지 않습니다."""
from pathlib import Path
import ast, difflib, hashlib, json, re, argparse, os, shutil, tempfile
BASE = Path(__file__).resolve().parent

def digest(data):
    return hashlib.sha256(data).hexdigest()

def app_id(files):
    return digest(json.dumps({k:digest(v) for k,v in files.items()},sort_keys=True).encode())

def check_secret(data, name):
    pattern = rb"sk-[a-zA-Z0-9_-]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|postgresql(?:\+psycopg)?://\w+:[^@\s]{4,}@"
    if re.search(pattern, data):
        raise SystemExit(f'{name}에 자격증명으로 보이는 값이 있습니다. 환경변수로 분리하세요.')

def current():
    files={p.relative_to(BASE/'app').as_posix():p.read_bytes() for p in (BASE/'app').rglob('*.py')}
    info=json.loads((BASE/'origin.json').read_text(encoding='utf8'))
    if not files or app_id(files)!=info['app_id']:
        raise SystemExit('배포본이 가져온 시점과 다릅니다. 새 실습 폴더로 원본을 다시 가져오세요.')
    return info

def adapt(name, text):
    # E5 인코딩·재정렬 로직은 유지하고 모델 생성과 장치 확인만 전환합니다.
    import_line='from app.core.preflight import require_cuda'
    if import_line not in text or 'require_cuda()' not in text:
        raise ValueError('사용자 정의 장치 처리')
    text=text.replace(import_line,'from app.core.preflight import require_device\nfrom deployment_support import revision_for, device_name')
    text=text.replace('require_cuda()', 'require_device(self.settings)')
    role='e5' if 'embeddings' in name else 'reranker'
    text,n=re.subn(r"""device\s*=\s*['"]cuda:0['"]""",
        f"device=device_name(), revision=revision_for('{role}'), local_files_only=True, trust_remote_code=False",text)
    if n!=1: raise ValueError('모델 생성부 확인 필요')
    text=re.sub(r"""['"]cuda:0['"]""","device_name()",text)
    return text

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path,help='app 폴더가 보이는 프로젝트 루트')
    parser.add_argument("--apply",action='store_true',help='미리 본 수정안을 새 배포 폴더에 반영')
    parser.add_argument("--use-standard-adapters",action='store_true',help='비표준 장치 코드라면 두 모델 연결 파일을 표준 구현으로 교체')
    a=parser.parse_args()
    root=a.folder.expanduser().resolve()/'app'
    if not (root/'agent.py').is_file() or not (root/'main.py').is_file():
        raise SystemExit('app/main.py와 app/agent.py가 함께 있는 상위 폴더를 지정하세요.')
    if (BASE/'app').exists() or (BASE/'origin.json').exists():
        raise SystemExit('기존 배포본 보호. 새 폴더에 실습 ZIP을 다시 풀어 작업하세요.')
    before={}
    for p in sorted(root.rglob('*.py')):
        if p.is_symlink() or not p.resolve().is_relative_to(root) or p.stat().st_size>2000000:
            raise SystemExit('링크 또는 큰 파일 확인: '+p.name)
        k=p.relative_to(root).as_posix()
        if any(t.startswith('.') for t in p.relative_to(root).parts) or '__pycache__' in p.parts:continue
        raw=p.read_bytes()
        check_secret(raw, k)
        tree=ast.parse(raw.decode('utf-8-sig'),filename=k)
        # Day30의 미작성 템플릿은 표준 예외와 자체 서비스 예외 두 형식을 모두 사용합니다.
        if any(isinstance(n, ast.Raise) and (
                'NotImplementedError' in ast.unparse(n) or
                any(isinstance(t, ast.Constant) and t.value == 'NOT_IMPLEMENTED' for t in ast.walk(n)))
                for n in ast.walk(tree)):
            raise SystemExit(k+'에 미완성 코드가 있습니다. 본인의 완료본인지 확인하세요.')
        before[k]=raw
    required=['core/preflight.py','core/settings.py','api/agent.py','rag/embeddings.py','rag/reranker.py']
    if not all(n in before for n in required) or b'create_app' not in before['main.py']:
        raise SystemExit('Day30 기본 구조와 다릅니다. 00번 문서의 호환성 항목을 확인하세요.')
    changed=dict(before)
    for n in ['core/preflight.py','rag/embeddings.py','rag/reranker.py']:
        text=before[n].decode('utf-8-sig').replace('\r\n','\n')
        if n.startswith('core/') or a.use_standard_adapters:
            new=(BASE/'adapters'/Path(n).name).read_text(encoding='utf8')
        else:
            try:new=adapt(n,text)
            except ValueError as e:raise SystemExit(f'{n} · {e}. 09번 문제 해결 문서를 확인하세요.')
        compile(new,n,'exec')
        print('\n'.join(difflib.unified_diff(text.splitlines(),new.splitlines(),fromfile='Day30/'+n,tofile='Day05/'+n,lineterm='',n=1)))
        changed[n]=new.encode('utf8')
    info={'app_id':app_id(changed),'original_id':app_id(before),'agent_sha256':digest(before['agent.py']),
          'python_files':len(before),'modified':[n for n in before if before[n]!=changed[n]]}
    print(json.dumps(info,indent=2))
    if not a.apply:
        print('미리보기만 수행했습니다. 변경 범위를 확인한 뒤 --apply를 붙이세요.');return
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        out=Path(tmp)/'app'
        for name,raw in changed.items():
            dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
        out.rename(BASE/'app')
    (BASE/'origin.json').write_text(json.dumps(info,indent=2),encoding='utf8')
    print('가져오기 완료 · 원본은 변경하지 않았습니다.')
if __name__=='__main__':main()


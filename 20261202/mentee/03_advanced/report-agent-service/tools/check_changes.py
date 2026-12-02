"""Day32 Backend 보호 검사. Frontend 구현은 비교하지 않는다."""
import argparse, ast, copy, hashlib, json
from pathlib import Path
from tools.common import ROOT, save

STATIC = {'app/static/index.html','app/static/styles.css','app/static/app.js'}

def digest(p):
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()

def norm_main(text):
    """강의 25~27p의 정적 파일 추가만 제거한 후 Day32 AST와 비교한다.
    임의의 코드를 제거하지 않는다. 지정된 mount/GET / 템플릿만 허용한다.
    """
    tree=ast.parse(text)
    # 정적 파일 제공에 필요한 import만 제거 (기존 import는 그대로 비교).
    body=[]
    for node in tree.body:
        if isinstance(node,ast.ImportFrom):
            allowed={'pathlib':{'Path'},'fastapi.staticfiles':{'StaticFiles'},'fastapi.responses':{'FileResponse'}}.get(node.module,set())
            node.names=[a for a in node.names if not(a.name in allowed and a.asname is None)]
            if not node.names: continue
        if isinstance(node,ast.FunctionDef) and node.name=='create_app':
            allowed_nodes=ast.parse("""static_dir = Path(__file__).resolve().parent / 'static'
app.mount('/static', StaticFiles(directory=static_dir), name='static')
@app.get('/', include_in_schema=False)
def index():
    return FileResponse(static_dir / 'index.html')
""").body
            expected=[ast.dump(n,include_attributes=False) for n in allowed_nodes]
            removed=[];new=[]
            for n in node.body:
                d=ast.dump(n,include_attributes=False)
                if d in expected: removed.append(d);continue
                # 34개 참조 파일의 main.py에는 제목/버전만 추가로 바뀐다.
                if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='FastAPI':
                    for kw in n.value.keywords:
                        if kw.arg=='title' and isinstance(kw.value,ast.Constant) and kw.value.value=='Day33 Report Agent Service':kw.value.value='Day32 Report Agent Service'
                        if kw.arg=='version' and isinstance(kw.value,ast.Constant) and kw.value.value=='1.2':kw.value.value='1.1'
                new.append(n)
            if removed and removed!=expected:raise ValueError('static block order/duplication')
            node.body=new
        body.append(node)
    tree.body=body
    return ast.dump(tree,include_attributes=False)

def inspect(root=ROOT, baseline=False):
    root=Path(root)
    manifest=json.loads((root/'docs/base_hash.json').read_text(encoding='utf-8'))
    issues=[]
    for name, expected in manifest.items():
        p=root/name
        if not p.is_file() or p.is_symlink() or digest(p)!=expected:issues.append('보호 파일 변경/누락: '+name)
    allowed=set(manifest)|STATIC|{'app/main.py','app/services/report_steps.py'}
    # AI가 검사 기준 자체를 바꾸거나 신규 의존성을 추가하지 않았는지 확인한다.
    # prompts/ 및 수강생 기록/outputs는 작성 과제이므로 보호 대상에서 제외한다.
    for directory in ('app','tests','tools','fixtures','sql','postman'):
        for p in (root/directory).rglob('*'):
            name=p.relative_to(root).as_posix()
            if '__pycache__' in p.parts or p.suffix in {'.pyc','.pyo'}:continue
            if p.is_symlink():issues.append('symlink 금지: '+name)
            if p.is_file() and name not in allowed:issues.append('허용되지 않은 신규 파일: '+name)
    for name in ('package.json','package-lock.json','yarn.lock','pnpm-lock.yaml','node_modules','Dockerfile','compose.yaml','docker-compose.yml'):
        if (root/name).exists():issues.append('범위 외 개발 설정: '+name)
    # 해시 명세 자체는 신뢰할 수 있는 배포 ZIP 및 수동 Diff와 대조해야 한다.
    try:
        if (root/'app/main.py').is_symlink():raise ValueError('main symlink')
        main=(root/'app/main.py').read_text(encoding='utf-8')
        base=(root/'docs/base_main.txt').read_text(encoding='utf-8')
        if norm_main(main)!=norm_main(base):issues.append('main.py: 기존 로직 변경 또는 승인되지 않은 정적 파일 구현. docs/MAIN_PATCH.md 확인')
        if not baseline:
            block=next(n for n in ast.parse(main).body if isinstance(n,ast.FunctionDef) and n.name=='create_app')
            expected=ast.parse("""static_dir = Path(__file__).resolve().parent / 'static'
app.mount('/static', StaticFiles(directory=static_dir), name='static')
@app.get('/', include_in_schema=False)
def index():
    return FileResponse(static_dir / 'index.html')
""").body
            # Router 뒤, return app 직전에 세 문장이 정확하게 연결되어야 한다.
            if [ast.dump(n) for n in block.body[-4:-1]]!=[ast.dump(n) for n in expected]:issues.append('정적 파일 제공 코드 미구현/위치 오류')
    except (SyntaxError,ValueError,OSError,StopIteration):issues.append('main.py 문법/정적 파일 제공 계약 오류')
    if not baseline:
        for name in sorted(STATIC):
            p=root/name
            if not p.is_file() or p.is_symlink() or not p.stat().st_size:issues.append('Frontend 미생성/경로 오류: '+name)
        # 위험한 문자열의 간이 경고 (보안 검사 완료로 간주하지 않는다).
    return {'mode':'source_review','status':'passed' if not issues else 'failed','protected_files':len(manifest),'issues':issues,'note':'수동 git diff·UI·보안 검토와 실제 테스트 별도 필요'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--baseline',action='store_true');a=p.parse_args()
    result=inspect(baseline=a.baseline);save('changes.json',result)
    print(json.dumps(result,ensure_ascii=False,indent=2));return int(result['status']!='passed')
if __name__=='__main__':raise SystemExit(main())

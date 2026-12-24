"""실습 E5 CPU 모델. 캐시가 있으면 해시만 검사하고 인터넷을 사용하지 않는다."""
from pathlib import Path
import hashlib, os, shutil, urllib.request, time
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor
REV = '614241f622f53c4eeff9890bdc4f31cfecc418b3'
FILES = {
    'onnx/model.onnx':'ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665',
    'tokenizer.json':'0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39'
}
ROOT = Path(__file__).resolve().parent/'models'
def valid(p,digest):
    if not p.is_file(): return False
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()==digest
def fetch(source):
    target=ROOT/Path(source).name
    if valid(target, FILES[source]):
        print('OK',target.name,flush=True)
        return
    cache = Path(os.environ.get('HF_HOME',Path.home()/'.cache/huggingface'))/'hub/models--intfloat--multilingual-e5-small/snapshots'/REV/source
    tmp=target.with_suffix('.'+uuid4().hex+'.part')
    for attempt in range(3):
        try:
            if valid(cache,FILES[source]):
                shutil.copyfile(cache,tmp)
            else:
                print('E5 다운로드',source,flush=True)
                url=f'https://huggingface.co/intfloat/multilingual-e5-small/resolve/{REV}/{source}'
                with urllib.request.urlopen(url,timeout=90) as response, tmp.open('wb') as f:
                    shutil.copyfileobj(response,f,1024*1024)
            if not valid(tmp,FILES[source]): raise ValueError('SHA-256 불일치')
            tmp.replace(target)
            print('OK',target.name,flush=True)
            return
        except Exception:
            if attempt==2: raise
            time.sleep(2)
        finally: tmp.unlink(missing_ok=True)
if __name__=='__main__':
    ROOT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool: list(pool.map(fetch,FILES))

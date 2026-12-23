"""TODO와 독립적인 사전 검사. 실제 서버/모델이 없으면 실패를 명시한다."""
from pathlib import Path
import sys, argparse, hashlib, json, os, importlib.metadata as md
ROOT=Path(__file__).resolve().parent.parent

from dotenv import dotenv_values
# psycopg는 PGPASSWORD를 읽습니다. 빈 값은 건너뛰므로 기존 pgpass.conf도 사용할 수 있습니다.
for name,value in dotenv_values(Path.cwd()/'.env',encoding='utf-8-sig',interpolate=False).items():
    if name in {'PGHOST','PGPORT','PGDATABASE','PGUSER','PGPASSWORD','PGPASSFILE','E5_REVISION','HF_HOME','HF_HUB_CACHE'} and value:
        os.environ.setdefault(name,value)

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--db',action='store_true');p.add_argument('--model',action='store_true');a=p.parse_args();r={};ok=True
    for name in ('numpy','matplotlib','Pillow','openpyxl','python-dotenv'):
        try:r[name]=md.version(name)
        except md.PackageNotFoundError:r[name]='missing';ok=False
    files=ROOT/'semester_02_datasets'; count=0
    expected={'01_structured/csv/iris/iris.csv','01_structured/excel/iris_measurements.xlsx','02_semi_structured/html/nginx_index.html','03_images/cat/chelsea.png','06_documents/pdf/biber.pdf','01_structured/excel/dry_bean/Dry_Bean_Dataset.xlsx'}
    seen=set()
    try:
        for line in (files/'included_checksums.sha256').read_text(encoding='utf-8').splitlines():
            h,name=line.split('  ',1); f=files/name
            valid=name in expected and name not in seen and f.is_file() and sha(f)==h
            seen.add(name);ok=ok and valid;count+=int(valid)
        ok=ok and seen==expected and count==6
    except (OSError,ValueError): ok=False
    r['source_hashes']=f'{count}/6';r['python']=sys.version.split()[0];ok=ok and sys.version_info>=(3,10)
    for day,key in [('day02','files'),('day03','outputs')]:
        try:
            d=ROOT/'previous_results'/day;m=json.loads((d/'preprocessing_manifest.json').read_text(encoding='utf-8-sig'));n=sum((d/f).is_file() and sha(d/f)==h for f,h in m[key].items());r[day]=f'{n}/{len(m[key])}';ok=ok and n==len(m[key])
        except Exception as e:r[day]=type(e).__name__;ok=False
    try:
        b=ROOT/'previous_results/day02_drybean'
        data=json.loads((b/'handoff.json').read_text(encoding='utf-8-sig'))
        valid=all(sha(b/name)==data[k] for name,k in [('drybean/processed.csv','processed_sha256'),('drybean/preprocessing_manifest.json','manifest_sha256'),('data/mapping.drybean.json','mapping_sha256'),('data/raw/own/Dry_Bean_Dataset.xlsx','source_sha256')])
        r['dry_bean']='pass' if valid else 'failed';ok=ok and valid
    except Exception:r['dry_bean']='failed';ok=False
    r['db']='not_run';r['model']='not_run'
    if a.db:
        try:
            import psycopg
            if os.environ.get('PGDATABASE')!='day04_etl':raise ValueError('PGDATABASE=day04_etl 필요')
            with psycopg.connect(dbname='day04_etl',connect_timeout=5,autocommit=True) as conn,conn.cursor() as cur:
                cur.execute("SELECT current_database(),current_user,current_setting('server_version')");db,user,version=cur.fetchone()
                cur.execute("SELECT e.extversion,n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='vector'");ext=cur.fetchone()
                if not ext or ext[1]!='public' or tuple(int(x) for x in ext[0].split('.')[:3])<(0,7,0):raise ValueError('pgvector(public) 0.7 이상 활성화 필요')
                if db!='day04_etl':raise ValueError('실습 전용 DB만 사용')
                cur.execute("SELECT public.vector_dims('[1,0]'::public.vector),public.vector_norm('[1,0]'::public.vector)");dims,norm=cur.fetchone()
                if dims!=2 or abs(norm-1)>1e-6:raise ValueError('vector 함수 검사 실패')
                r['db']={'status':'connected','db':db,'user':user,'version':version,'pgvector':ext[0]}
        except Exception as e:r['db']={'status':'not_run','reason':str(e) if type(e) is ValueError else type(e).__name__};ok=False
    if a.model:
        try:
            from huggingface_hub import snapshot_download
            from sentence_transformers import SentenceTransformer
            snap=Path(snapshot_download('intfloat/multilingual-e5-small',revision=os.environ.get('E5_REVISION') or 'main',local_files_only=True));model=SentenceTransformer(str(snap),device='cpu',local_files_only=True,trust_remote_code=False)
            if (model.get_embedding_dimension() if hasattr(model,'get_embedding_dimension') else model.get_sentence_embedding_dimension())!=384:raise ValueError('모델 차원 불일치')
            r['model']={'status':'loaded_no_document_inference','revision':snap.name,'dimension':384,'max_seq_length':model.max_seq_length}
        except Exception as e:r['model']={'status':'not_run','reason':type(e).__name__};ok=False
    r['base_check']='pass' if ok else 'failed';print(json.dumps(r,ensure_ascii=False,indent=2));return 0 if ok else 1
if __name__=='__main__':raise SystemExit(main())

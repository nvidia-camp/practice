from pathlib import Path
import csv, json, hashlib, math, os, re, uuid
from collections import Counter
from datetime import datetime, timezone

MODEL_ID = 'intfloat/multilingual-e5-small'
DIM = 384
MEAS = ['sepal_length_cm','sepal_width_cm','petal_length_cm','petal_width_cm']
FEATURES = MEAS + ['petal_area_proxy','petal_ratio']
SPECIES = {0:'setosa',1:'versicolor',2:'virginica'}
TABLES = ('source_files','iris_records','document_records','document_chunks','pdf_table_rows','excel_records','image_assets','structured_records')

def require(ok, message):
    if not ok: raise ValueError(message)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def digest(obj):
    data = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def _reject_constant(value):
    raise ValueError('JSON 비유한 수치: '+value)

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), parse_constant=_reject_constant)

def read_jsonl(path):
    with Path(path).open(encoding='utf-8-sig') as f:
        return [json.loads(line, parse_constant=_reject_constant) for line in f if line.strip()]

def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader=csv.DictReader(f)
        require(reader.fieldnames and len(set(reader.fieldnames))==len(reader.fieldnames),'CSV Header 오류')
        rows=list(reader)
        require(all(None not in r and None not in r.values() for r in rows),'CSV 열 수 불일치')
        return rows

def inside(root, rel):
    root = Path(root).resolve(); require(isinstance(rel,(str,Path)) and not Path(rel).is_absolute(),'Manifest 경로는 상대경로여야 함'); p = (root / rel).resolve()
    require(p.is_relative_to(root), '상대 경로가 입력 폴더를 벗어났습니다.')
    return p

def check_hashes(root, mapping):
    require(isinstance(mapping,dict) and bool(mapping),'Manifest 해시 목록이 비어 있음')
    for name, expected in mapping.items():
        p = inside(root, name)
        require(re.fullmatch(r'[0-9a-f]{64}',expected or '') and p.is_file() and sha(p) == expected, f'누락/해시 불일치: {name}')

def read_config(path='project.json'):
    p=Path(path).resolve(); c=read_json(p)
    # 설정 상대 경로는 project.json 위치 기준으로 해석한다.
    for k in ['datasets_root','structured','unstructured','collection']:
        c[k]=str((p.parent / c[k]).resolve())
    c['source_paths']={k:str((p.parent/v).resolve()) for k,v in c.get('source_paths',{}).items()}
    c['_config_path']=str(p)
    require(c.get('level') in ('basic','intermediate','advanced'),'level 설정 확인')
    require(c.get('structured_mode','iris') in ('iris','mapped'),'structured_mode 설정 확인')
    require(type(c.get('batch_size',16)) is int and 1<=c.get('batch_size',16)<=64,'batch_size: 1~64')
    c['batch_size']=c.get('batch_size',16)
    if c.get('structured_mapping'):
        c['structured_mapping']=str((p.parent/c['structured_mapping']).resolve())
    if c.get('day21_receipt') is True:
        from common.transfer import bind
        return bind(c)
    return c

def get_source_path(c, sha256, catalog):
    if sha256 in c['source_paths']:
        p=Path(c['source_paths'][sha256])
    else:
        require(sha256 in catalog, '원천 경로를 source_paths에 등록하세요: '+sha256[:12])
        p=inside(c['datasets_root'], catalog[sha256]['local_path'])
    require(p.is_file() and sha(p)==sha256, '원천 파일 누락/해시 불일치: '+p.name)
    return p


def contains_nul(value):
    if isinstance(value,str): return '\x00' in value
    if isinstance(value,dict): return any(contains_nul(k) or contains_nul(v) for k,v in value.items())
    if isinstance(value,(list,tuple)): return any(contains_nul(v) for v in value)
    return False

def row_with_hash(values):
    return {**values, 'payload_sha256':digest(values)}

def write_json(path,obj):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')

def write_csv(path,rows,fields):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    with Path(path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

def unique_keys(rows,table):
    ids=[next(iter(r.values())) for r in rows] # 강의 DDL의 첫 필드는 PK
    require(len(ids)==len(set(ids)),table+' 고유 Key 중복')
    return ids

def key_fields(rows):
    return list(rows[0]) if rows else []

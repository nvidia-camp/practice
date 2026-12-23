"""강의자료의 import 예제 호환용. 실제 교시 모듈의 함수를 그대로 참조한다."""
from common.storage import *
from common.database import *
from common.config import module
prepare=module(3,'transformer').prepare
plan_incremental=module(6,'incremental_loader').plan_incremental
load_model=module(4,'embedding').load_model
encode=module(4,'embedding').encode
verify_db=module(7,'validator').verify_db
insert_rows=module(3,'relational_loader').insert_rows

def load_relational(conn,rows):
    r=module(3,'relational_loader').load_relational(conn,rows,read_config(ROOT/'project.json')['level'])
    return r['run_id'],r['stats']

def load_embeddings(conn,rows,model,contract,key):
    r=module(5,'vector_loader').load_embeddings(conn,rows,model,contract,key)
    return r['run_id'],r['stats']

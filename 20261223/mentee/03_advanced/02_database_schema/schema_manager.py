"""2교시: 실제 연결과 DDL 확인."""
from common.database import *

def prepare_schema(conn,out):
    info=check_db(conn); inv=ensure_schema(conn)
    report={'db_status':'connected','database':info,'table_count':len({r['table'] for r in inv}),'schema_status':'checked'}
    write_json(out/'dbcheck.json',report)
    write_csv(out/'schema_inventory.csv',inv,['table','column','type','udt','nullable'])
    return report

def run(out):
    with connect() as conn: return prepare_schema(conn,out)

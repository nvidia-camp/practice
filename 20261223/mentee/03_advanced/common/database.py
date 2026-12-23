"""공통 DB 경계: 실제 PostgreSQL만 사용하며 비밀번호를 저장하거나 출력하지 않는다."""
from common.storage import *
from common.config import ROOT
from contextlib import contextmanager

ALL_TABLES=TABLES+('embedding_models','chunk_embeddings','etl_runs','etl_run_items','etl_errors')
MIN_VECTOR=(0,7,0)  # vector_norm 지원 기준

# DDL과 실제 DB의 컬럼/키 규격을 비교한다. 구형 실습 테이블을 자동 삭제하지 않는다.
COLUMN_CONTRACT={
    'source_files': 'source_sha256:text source_file:text source_url:text license:text kind:text payload_sha256:text',
    'iris_records': 'record_id:text source_sha256:text rules_version:text schema_sha256:text sample_id:int4 sepal_length_cm:float8 sepal_width_cm:float8 petal_length_cm:float8 petal_width_cm:float8 petal_area_proxy:float8 petal_ratio:float8 target:int2 species:text payload_sha256:text',
    'structured_records': 'record_id:text source_sha256:text rules_version:text schema_sha256:text mapping_sha256:text values_json:jsonb payload_sha256:text',
    'document_records': 'record_id:text source_sha256:text page_number:int4? content_type:text text:text metadata:jsonb payload_sha256:text',
    'document_chunks': 'chunk_id:text record_id:text source_chunk_id:text start_char:int4 end_char:int4 chunk_size:int4 overlap:int4 text:text payload_sha256:text',
    'pdf_table_rows': 'table_row_id:text source_sha256:text page_number:int4 row_number:int4 biber_version:text biblatex_version:text payload_sha256:text',
    'excel_records': 'excel_id:text source_sha256:text sheet:text excel_row:int4 values_json:jsonb payload_sha256:text',
    'image_assets': 'asset_id:text source_sha256:text relative_path:text output_sha256:text shape:jsonb label:text review_status:text payload_sha256:text',
    'embedding_models': 'model_key:text contract:jsonb',
    'chunk_embeddings': 'chunk_id:text model_key:text embedding:vector',
    'etl_runs': 'run_id:text phase:text status:text started_at:timestamptz finished_at:timestamptz? quality_status:text',
    'etl_run_items': 'run_id:text table_name:text attempted:int4 inserted:int4 skipped:int4',
    'etl_errors': 'error_id:int8 run_id:text phase:text error_code:text created_at:timestamptz?',
}
PK_CONTRACT={'source_files': ('source_sha256',), 'iris_records': ('record_id',), 'structured_records': ('record_id',), 'document_records': ('record_id',), 'document_chunks': ('chunk_id',), 'pdf_table_rows': ('table_row_id',), 'excel_records': ('excel_id',), 'image_assets': ('asset_id',), 'embedding_models': ('model_key',), 'chunk_embeddings': ('chunk_id', 'model_key'), 'etl_runs': ('run_id',), 'etl_run_items': ('run_id', 'table_name'), 'etl_errors': ('error_id',)}
FK_CONTRACT=[('iris_records', ('source_sha256',), 'source_files', ('source_sha256',)), ('structured_records', ('source_sha256',), 'source_files', ('source_sha256',)), ('document_records', ('source_sha256',), 'source_files', ('source_sha256',)), ('pdf_table_rows', ('source_sha256',), 'source_files', ('source_sha256',)), ('excel_records', ('source_sha256',), 'source_files', ('source_sha256',)), ('image_assets', ('source_sha256',), 'source_files', ('source_sha256',)), ('document_chunks', ('record_id',), 'document_records', ('record_id',)), ('chunk_embeddings', ('chunk_id',), 'document_chunks', ('chunk_id',)), ('chunk_embeddings', ('model_key',), 'embedding_models', ('model_key',)), ('etl_run_items', ('run_id',), 'etl_runs', ('run_id',)), ('etl_errors', ('run_id',), 'etl_runs', ('run_id',))]

def verify_schema_contract(inventory,constraints):
    # inventory는 실제 information_schema 결과. 컬럼 타입과 NULL 허용 조건까지 대조한다.
    for table,description in COLUMN_CONTRACT.items():
        expected={item.split(':')[0]:(item.split(':')[1].rstrip('?'),'YES' if item.endswith('?') else 'NO') for item in description.split()}
        actual={r['column']:(r['udt'],r['nullable']) for r in inventory if r['table']==table}
        require(actual==expected,table+' 컬럼 규격 불일치: 제공 schema.sql과 기존 교육용 DB를 비교하세요.')
    pks={}; fks=set()
    for table,kind,validated,keys,parent_schema,parent_table,parent_keys in constraints:
        if kind=='p': pks[table]=tuple(keys)
        if kind=='f' and validated and parent_schema=='day04_lab':
            fks.add((table,tuple(keys),parent_table,tuple(parent_keys)))
    require(all(pks.get(t)==key for t,key in PK_CONTRACT.items()),'실제 PK 컬럼 규격 불일치')
    require(set(FK_CONTRACT)<=fks,'실제 FK 컬럼/참조 테이블 규격 불일치')
    return True

def require_rights(confirmed):
    require(confirmed,'강사가 원천의 교육용 적재/Embedding 이용조건을 확인한 뒤 --confirm-use-rights를 사용하세요.')

def connect():
    try:
        import psycopg
    except ImportError as exc:
        raise ValueError('psycopg 미설치: 상위 requirements_db.txt 설치 후 재실행') from exc
    require(os.environ.get('PGDATABASE')=='day04_etl','PGDATABASE=day04_etl 설정 필요 (기존 서비스 DB 금지)')
    # DSN을 출력하지 않는다. PGHOST/PGPORT/PGUSER와 pgpass를 libpq가 읽는다.
    conn=psycopg.connect(dbname='day04_etl',connect_timeout=5,autocommit=True,options='-c search_path=day04_lab,public -c statement_timeout=120000 -c lock_timeout=10000')
    if conn.info.dbname!='day04_etl':
        conn.close(); raise ValueError('실습 전용 DB가 아님')
    return conn

def check_db(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT current_database(), current_user, current_setting('server_version')")
        db,user,version=cur.fetchone()
        # TODO 20261223-A-02-01 · 현재 연결된 DB가 day04_etl인지 검사 [필수]
        # 입력과 수행 · 쿼리 결과 db가 교육용 이름 day04_etl과 같은지 require로 확인하세요.
        # 판단 기준 · 현재 연결이 예상한 DB인지 한 번 더 확인하면 다른 서비스 DB에 DDL이 적용되는 것을 막습니다.
        # 확인 · 이름이 다르면 ValueError로 중단합니다.
        # BEGIN 20261223-A-02-01
        raise NotImplementedError("20261223-A-02-01 · 현재 연결된 DB가 day04_etl인지 검사")
        # END 20261223-A-02-01
        cur.execute("SELECT e.extversion,n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='vector'")
        ext=cur.fetchone()
        require(ext and ext[1]=='public','대상 DB에 pgvector(public) 설치/활성화 필요')
        nums=tuple(int(v) for v in re.findall(r'\d+',ext[0])[:3])
        require(nums>=MIN_VECTOR,'pgvector 0.7 이상 필요: 기존 설치 버전 확인')
        return {'database':db,'user':user,'version':version,'pgvector':ext[0]}

def schema_inventory(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT table_name,column_name,data_type,udt_name,is_nullable FROM information_schema.columns WHERE table_schema='day04_lab' ORDER BY table_name,ordinal_position")
        return [dict(zip(('table','column','type','udt','nullable'),r)) for r in cur.fetchall()]

def check_schema(conn):
    inventory=schema_inventory(conn)
    # TODO 20261223-A-02-02 · 조회 결과의 테이블 이름 집합 만들기 [필수]
    # 입력과 수행 · inventory의 각 행에서 table 항목만 뽑아 이름 집합 names를 만드세요.
    # 판단 기준 · 열 단위로 조회한 결과에는 같은 테이블이 반복되므로 set으로 중복을 제거합니다.
    # 확인 · 빠진 필수 테이블이 있으면 다음 검사가 중단합니다.
    # BEGIN 20261223-A-02-02
    raise NotImplementedError("20261223-A-02-02 · 조회 결과의 테이블 이름 집합 만들기")
    # END 20261223-A-02-02
    require(set(ALL_TABLES)<=names,'Schema 누락: sql/schema.sql 실행 여부 확인')
    # 핵심 제약을 실제 DB에서 확인한다. 호환되지 않는 기존 테이블을 덮어쓰지 않는다.
    with conn.cursor() as cur:
        cur.execute("SELECT format_type(a.atttypid,a.atttypmod) FROM pg_attribute a WHERE a.attrelid='day04_lab.chunk_embeddings'::regclass AND a.attname='embedding'")
        require(cur.fetchone() in (('vector(384)',),('public.vector(384)',)),'벡터 컬럼 규격 불일치')
        # pg_constraint의 실제 컬럼 번호를 이름으로 변환해 복합 PK와 FK까지 검증한다.
        cur.execute("""SELECT c.relname::text, con.contype::text, con.convalidated,
            ARRAY(SELECT a.attname::text FROM unnest(con.conkey) WITH ORDINALITY AS k(attnum,ord)
                  JOIN pg_attribute a ON a.attrelid=con.conrelid AND a.attnum=k.attnum ORDER BY k.ord),
            pn.nspname::text, pc.relname::text,
            ARRAY(SELECT a.attname::text FROM unnest(con.confkey) WITH ORDINALITY AS k(attnum,ord)
                  JOIN pg_attribute a ON a.attrelid=con.confrelid AND a.attnum=k.attnum ORDER BY k.ord)
            FROM pg_constraint con JOIN pg_class c ON c.oid=con.conrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            LEFT JOIN pg_class pc ON pc.oid=con.confrelid
            LEFT JOIN pg_namespace pn ON pn.oid=pc.relnamespace
            WHERE n.nspname='day04_lab' AND con.contype IN ('p','f')""")
        verify_schema_contract(inventory,cur.fetchall())
    return inventory

def ensure_schema(conn):
    check_db(conn)
    # 강의 DDL에는 BEGIN/COMMIT이 있으므로 그 부분을 제거해 하나의 명시적 트랜잭션으로 실행.
    ddl=(ROOT/'sql/schema.sql').read_text(encoding='utf-8')
    ddl=ddl.replace('\nBEGIN;','\n',1).rsplit('COMMIT;',1)[0]
    with conn.transaction(),conn.cursor() as cur:
        cur.execute(ddl,prepare=False)
        # 기존 테이블과 규격 불일치 시 이번 DDL 변경도 rollback.
        return check_schema(conn)

def new_run(conn,phase):
    rid=uuid.uuid4().hex
    with conn.transaction(),conn.cursor() as cur:
        cur.execute('INSERT INTO day04_lab.etl_runs(run_id,phase,status) VALUES(%s,%s,%s)',(rid,phase,'running'))
    return rid

def finish_run(cur,rid,status):
    cur.execute('UPDATE day04_lab.etl_runs SET status=%s,finished_at=now() WHERE run_id=%s',(status,rid))

def record_stats(cur,rid,table,stat):
    cur.execute('INSERT INTO day04_lab.etl_run_items(run_id,table_name,attempted,inserted,skipped) VALUES(%s,%s,%s,%s,%s)',(rid,table,stat['attempted'],stat['inserted'],stat['skipped']))

def record_failure(conn,rid,phase,exc):
    # 데이터가 롤백된 뒤 별도 트랜잭션으로 실패 이력을 남긴다.
    # 연결 자체가 끊겼다면 호출자의 JSON 실패 기록이 남고 DB run은 running일 수 있다.
    try:
        with conn.transaction(),conn.cursor() as cur:
            cur.execute('INSERT INTO day04_lab.etl_errors(run_id,phase,error_code) VALUES(%s,%s,%s)',(rid,phase,type(exc).__name__))
            finish_run(cur,rid,'failed')
        return True
    except Exception:
        return False

def run_items(conn,rids):
    with conn.cursor() as cur:
        cur.execute('SELECT run_id,table_name,attempted,inserted,skipped FROM day04_lab.etl_run_items WHERE run_id=ANY(%s) ORDER BY run_id,table_name',(list(rids),))
        return [dict(zip(('run_id','table_name','attempted','inserted','skipped'),r)) for r in cur.fetchall()]

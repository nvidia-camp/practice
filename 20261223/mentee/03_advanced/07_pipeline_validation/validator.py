"""7교시: 실제 DB 값과 파일을 대조한다. 검증 공통 함수는 3·5교시에서도 재사용한다."""
from common.database import *
from common.config import module

def same_value(a,b):
    # JSONB canonicalizes number spellings (e.g. 1e0 vs 1). Do not confuse booleans with numbers.
    if isinstance(a,bool) or isinstance(b,bool): return type(a) is type(b) and a==b
    if isinstance(a,dict) and isinstance(b,dict): return a.keys()==b.keys() and all(same_value(a[k],b[k]) for k in a)
    if isinstance(a,list) and isinstance(b,list): return len(a)==len(b) and all(same_value(x,y) for x,y in zip(a,b))
    return a==b

def verify_db(conn,rows,model_key=None,contract=None):
    from psycopg import sql
    result={}
    with conn.cursor() as cur:
        for t,rr in rows.items():
            if not rr: result[t]=0; continue
            keys=list(rr[0]); pk=keys[0]; ids=[r[pk] for r in rr]
            cur.execute(sql.SQL('SELECT {} FROM day04_lab.{} WHERE {}=ANY(%s)').format(sql.SQL(',').join(map(sql.Identifier,keys)),sql.Identifier(t),sql.Identifier(pk)),(ids,))
            actual={}
            expected={r[pk]:r for r in rr}
            for vals in cur.fetchall():
                r=dict(zip(keys,vals)); wanted=expected.get(r[pk])
                require(wanted is not None and same_value(r,wanted),t+' 실제 저장된 값/해시 불일치')
                actual[r[pk]]=r['payload_sha256']
            require(actual=={k:r['payload_sha256'] for k,r in expected.items()},t+' 적재 데이터 검증 실패'); result[t]=len(actual)
        if model_key:
            cur.execute('SELECT contract FROM day04_lab.embedding_models WHERE model_key=%s',(model_key,))
            stored=cur.fetchone()
            require(stored is not None and digest(stored[0])==model_key and (contract is None or stored[0]==contract),'DB 모델 계약 불일치')
            ids=[r['chunk_id'] for r in rows['document_chunks']]
            cur.execute('SELECT count(*) FROM day04_lab.chunk_embeddings WHERE model_key=%s AND chunk_id=ANY(%s) AND public.vector_dims(embedding)=384 AND abs(public.vector_norm(embedding)-1)<0.0001',(model_key,ids))
            n=cur.fetchone()[0]; require(n==len(ids),'벡터 검증 실패'); result['chunk_embeddings']=n
    return result


def validate_rows(rows):
    # 파일 기반 검사: SQL 검증과 구분. 모든 PK/FK 및 원문 offset을 한 번 더 확인.
    for t,rr in rows.items():
        unique_keys(rr,t)
        for r in rr:
            require(digest({k:v for k,v in r.items() if k!='payload_sha256'})==r['payload_sha256'],t+' payload 해시 불일치')
    sources={r['source_sha256'] for r in rows['source_files']}
    for t in ('iris_records','structured_records','document_records','pdf_table_rows','excel_records','image_assets'):
        require(all(r['source_sha256'] in sources for r in rows[t]),t+' 원천 FK 불일치')
    docs={r['record_id']:r for r in rows['document_records']}
    for c in rows['document_chunks']:
        require(c['record_id'] in docs,'Chunk FK 누락')
        d=docs[c['record_id']]
        # TODO 20261223-A-07-03 · 원문 부분 문자열 대조 [필수]
        # 입력과 수행 · d의 text를 c의 start_char부터 end_char 직전까지 잘라 c의 text와 같은지 require로 검증하세요.
        # 판단 기준 · 문자 위치의 끝은 포함하지 않습니다. 바이트 오프셋으로 해석하면 한글에서 틀릴 수 있습니다.
        # 확인 · 한 글자라도 다르면 추적 오류입니다.
        # BEGIN 20261223-A-07-03
        raise NotImplementedError("20261223-A-07-03 · 원문 부분 문자열 대조")
        # END 20261223-A-07-03
    return {t:len(rr) for t,rr in rows.items()}

def rollback_probe(conn):
    # 합성 오류 Fixture: 실제 원천을 바꾸지 않으며 오직 TEMP 테이블에서 FK 실패를 발생시킨다.
    from psycopg.errors import ForeignKeyViolation
    with conn.transaction(),conn.cursor() as cur:
        cur.execute('CREATE TEMP TABLE day04_probe_parent(id integer PRIMARY KEY) ON COMMIT PRESERVE ROWS')
        cur.execute('CREATE TEMP TABLE day04_probe_child(id integer PRIMARY KEY,parent_id integer REFERENCES pg_temp.day04_probe_parent(id)) ON COMMIT PRESERVE ROWS')
    rejected=False
    try:
        with conn.transaction(),conn.cursor() as cur:
            cur.execute('INSERT INTO pg_temp.day04_probe_parent VALUES(1)')
            cur.execute('INSERT INTO pg_temp.day04_probe_child VALUES(1,999)')
    except ForeignKeyViolation:
        # TODO 20261223-A-07-04 · 예상한 FK 위반을 구분해 기록 [필수]
        # 입력과 수행 · 예상한 ForeignKeyViolation을 잡은 위치에서 rejected를 참으로 바꾸세요.
        # 판단 기준 · 다른 예외까지 성공으로 간주하면 접속 오류도 롤백 확인으로 오인할 수 있습니다.
        # 확인 · 예상한 위반이 없으면 실패해야 합니다.
        # BEGIN 20261223-A-07-04
        raise NotImplementedError("20261223-A-07-04 · 예상한 FK 위반을 구분해 기록")
        # END 20261223-A-07-04
    with conn.cursor() as cur:
        cur.execute('SELECT count(*) FROM pg_temp.day04_probe_parent');after=cur.fetchone()[0]
        cur.execute('SELECT count(*) FROM pg_temp.day04_probe_child');children=cur.fetchone()[0]
        cur.execute('DROP TABLE pg_temp.day04_probe_child')
        cur.execute('DROP TABLE pg_temp.day04_probe_parent')
    # TODO 20261223-A-07-02 · 실패 후 부모·자식 변경이 모두 취소되었는지 확인 [필수]
    # 입력과 수행 · rejected가 참이고 after와 children이 모두 0인지 require로 검사하세요.
    # 판단 기준 · 예상한 외래 키 위반이 발생했는지와 부모·자식 변경이 모두 취소됐는지를 함께 봅니다.
    # 확인 · 한 행이라도 남으면 롤백 성공으로 판정할 수 없습니다.
    # BEGIN 20261223-A-07-02
    raise NotImplementedError("20261223-A-07-02 · 실패 후 부모·자식 변경이 모두 취소되었는지 확인")
    # END 20261223-A-07-02
    return {'evidence':'postgresql_temp_fk_fixture','fk_rejected':rejected,'parent_rows_after':after,'child_rows_after':children,'status':'pass'}

def verify_run_stats(result):
    # DB의 etl_run_items에서 실제 읽어온 값과 처리 함수의 결과를 대조.
    evidence=result['evidence']; stats=result['stats']
    if 'attempted' in stats: stats={'chunk_embeddings':stats}
    rid=result.get('run_id')
    require(isinstance(rid,str) and bool(rid),'실행 ID 누락')
    require(all(r.get('run_id')==rid for r in evidence),'다른 실행 ID의 통계 혼입')
    by_table={r['table_name']:{k:r[k] for k in ('attempted','inserted','skipped')} for r in evidence}
    require(len(evidence)==len(by_table) and by_table==stats,'DB 실행 이력과 처리 통계 불일치/중복')
    require(all(all(type(s[k]) is int and s[k]>=0 for k in ('attempted','inserted','skipped')) and s['attempted']==s['inserted']+s['skipped'] for s in stats.values()),'적재 건수 대조 실패')
    return True


def verify_completed_run(conn,result):
    rid=result.get('run_id')
    require(isinstance(rid,str) and bool(rid),'실행 ID 누락')
    phase='embedding' if 'attempted' in result['stats'] else 'relational'
    with conn.cursor() as cur:
        cur.execute('SELECT phase,status,finished_at IS NOT NULL FROM day04_lab.etl_runs WHERE run_id=%s',(rid,))
        require(cur.fetchone()==(phase,'completed',True),'DB 실행 상태/단계 불일치')
    verify_run_stats({**result,'evidence':run_items(conn,[rid])})
    return True

def quality_report(rows,audit,conn=None,model_key=None,contract=None,replay=None,run_results=()):
    counts=validate_rows(rows)
    # TODO 20261223-A-07-01 · 실제 매핑 건수와 입력 검증 결과 비교 [필수]
    # 입력과 수행 · 계산한 counts 사전과 audit에 기록된 counts 사전이 같은지 require로 확인하세요.
    # 판단 기준 · 합계가 같아도 테이블별 수는 다를 수 있으므로 키와 값을 전부 대조합니다.
    # 확인 · Dry Bean은 structured_records 13,611행입니다.
    # BEGIN 20261223-A-07-01
    raise NotImplementedError("20261223-A-07-01 · 실제 매핑 건수와 입력 검증 결과 비교")
    # END 20261223-A-07-01
    if audit.get('dataset')=='dry_bean':
        from common.transfer import choose_rows
        kept,pairs=choose_rows(rows['structured_records'])
        require(len(kept)+len(pairs)==counts['structured_records'],'후보와 원본 행 수 대조')
    db=verify_db(conn,rows,model_key,contract) if conn is not None else None
    if conn is not None:
        require(all(db[t]==n for t,n in counts.items()),'DB 실제 건수 불일치')
        for r in run_results:
            # 검증 시점에 실제 DB 이력을 다시 읽는다. 함수 반환값만 신뢰하지 않는다.
            verify_completed_run(conn,r)
    checks=[
        {'rule_id':'ETL-001','status':'pass','evidence':'source & manifest SHA-256 (files)'},
        {'rule_id':'ETL-002','status':'pass','evidence':'mapping / type / input schema'},
        {'rule_id':'ETL-003','status':'pass' if db is not None else 'not_run','evidence':'DB actual per-key counts' if db is not None else 'file counts only'},
        {'rule_id':'ETL-004','status':'pass' if db is not None else 'not_run','evidence':'PK and exact stored rows' if db is not None else 'file key uniqueness only'},
        {'rule_id':'ETL-005','status':'pass' if db is not None else 'not_run','evidence':'DB FK / matching rows' if db is not None else 'file reference check only'},
        {'rule_id':'ETL-006','status':'pass' if db is not None and model_key else 'not_run','evidence':'actual pgvector count/dimension/norm and model contract'},
        {'rule_id':'ETL-007','status':'pass','evidence':'file source/page/offset/coverage; DB values checked when connected'},
        {'rule_id':'ETL-008','status':'pass' if replay is True else 'not_run','evidence':'actual repeat load inserted=0' if replay is True else 'not yet repeated'}]
    if audit.get('dataset')=='dry_bean':
        checks.append({'rule_id':'BEAN-001','status':'pass','evidence':f"DB input {counts['structured_records']}, candidate {len(kept)}, pairs {len(pairs)}"})
    return {'quality_status':'review_required','training_approved':False,'checks':checks,'counts':counts,'verified_db_counts':db,'db_status':'verified_review_only' if db is not None else 'not_run','embedding_status':'verified_review_only' if db is not None and model_key else 'not_run','technical_complete':all(r['status']=='pass' for r in checks)}

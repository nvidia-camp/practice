"""5교시: 실제 E5 벡터만 pgvector에 적재하고 동일 계약으로 검색한다."""
from common.database import *
from common.config import module
enc=module(4,'embedding')

def load_embeddings(conn,rows,model,contract,key,batch_size=16):
    from psycopg.types.json import Jsonb
    ids=[r['chunk_id'] for r in rows['document_chunks']]
    require(ids,'적재할 Chunk가 없습니다. 모델/벡터 단계 미완료.')
    require(key==digest(contract) and contract['dimension']==DIM,'모델 계약 Key 불일치')
    module(7,'validator').verify_db(conn,rows)
    rid=new_run(conn,'embedding')
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT chunk_id FROM day04_lab.chunk_embeddings WHERE model_key=%s AND chunk_id=ANY(%s)',(key,ids))
            seen={x[0] for x in cur.fetchall()}
        # TODO 20261223-A-05-01 · 이미 저장된 Chunk는 인코딩 대상에서 제외 [필수]
        # 입력과 수행 · rows의 document_chunks를 원래 순서로 순회하면서 chunk_id가 seen에 없는 항목만 pending에 넣으세요.
        # 판단 기준 · 같은 모델로 인코딩한 청크는 다시 계산할 필요가 없습니다. 모델 계약이 달라지면 seen도 달라집니다.
        # 확인 · 같은 모델과 입력의 재실행에서는 pending이 비어야 합니다.
        # BEGIN 20261223-A-05-01
        raise NotImplementedError("20261223-A-05-01 · 이미 저장된 Chunk는 인코딩 대상에서 제외")
        # END 20261223-A-05-01
        # 모델 추론은 장시간 DB 쓰기 트랜잭션을 잡지 않도록 먼저 수행.
        vectors=enc.encode(model,[r['text'] for r in pending],contract['passage_prefix'],batch_size) if pending else []
        # TODO 20261223-A-05-04 · 인코딩 결과와 신규 입력 수 대조 [필수]
        # 입력과 수행 · vectors의 행 수와 pending의 개수가 같은지 require로 확인하세요.
        # 판단 기준 · 누락된 벡터가 있으면 zip이 짧은 쪽에서 종료되어 일부 청크가 조용히 빠집니다.
        # 확인 · 인코딩 입력 하나에 벡터 하나가 대응해야 합니다.
        # BEGIN 20261223-A-05-04
        raise NotImplementedError("20261223-A-05-04 · 인코딩 결과와 신규 입력 수 대조")
        # END 20261223-A-05-04
        inserted=0
        with conn.transaction(),conn.cursor() as cur:
            cur.execute('INSERT INTO day04_lab.embedding_models(model_key,contract) VALUES(%s,%s) ON CONFLICT(model_key) DO NOTHING',(key,Jsonb(contract)))
            cur.execute('SELECT contract FROM day04_lab.embedding_models WHERE model_key=%s',(key,))
            require(cur.fetchone()[0]==contract,'DB에 저장된 모델 계약 불일치')
            for r,v in zip(pending,vectors):
                cur.execute('INSERT INTO day04_lab.chunk_embeddings(chunk_id,model_key,embedding) VALUES(%s,%s,%s::public.vector) ON CONFLICT(chunk_id,model_key) DO NOTHING RETURNING chunk_id',(r['chunk_id'],key,json.dumps(v.tolist(),allow_nan=False)))
                inserted+=int(cur.fetchone() is not None)
            module(7,'validator').verify_db(conn,rows,key,contract)
            stats={'attempted':len(ids),'inserted':inserted,'skipped':len(ids)-inserted}
            record_stats(cur,rid,'chunk_embeddings',stats); finish_run(cur,rid,'completed')
        return {'run_id':rid,'stats':stats,'encoded':len(pending),'model_key':key,'evidence':run_items(conn,[rid])}
    except Exception as exc:
        record_failure(conn,rid,'embedding',exc); raise

def vector_fingerprint(conn,rows,key):
    ids=[r['chunk_id'] for r in rows['document_chunks']]
    with conn.cursor() as cur:
        cur.execute('SELECT chunk_id,embedding::text FROM day04_lab.chunk_embeddings WHERE model_key=%s AND chunk_id=ANY(%s) ORDER BY chunk_id',(key,ids))
        records=cur.fetchall()
    require(len(records)==len(ids),'재실행 벡터 목록 불일치')
    return digest(records)

def search(conn,rows,model,contract,key,query,k=5,source_file=None):
    require(isinstance(query,str) and query.strip() and type(k) is int and 1<=k<=20,'질의와 Top-K(1~20) 확인')
    ids=[r['chunk_id'] for r in rows['document_chunks']]
    require(ids,'검색 대상 없음')
    module(7,'validator').verify_db(conn,rows,key,contract)
    # TODO 20261223-A-05-02 · 검색 질의를 query: 접두어로 인코딩 [필수]
    # 입력과 수행 · 질의 query 한 개를 목록으로 만들어 enc.encode에 model과 계약의 query_prefix를 함께 주고 첫 벡터를 q로 꺼내세요.
    # 판단 기준 · 단건도 배치 차원으로 반환되므로 첫 행을 선택해야 거리 계산의 입력이 됩니다.
    # 확인 · q는 길이 384인 벡터입니다.
    # BEGIN 20261223-A-05-02
    raise NotImplementedError("20261223-A-05-02 · 검색 질의를 query: 접두어로 인코딩")
    # END 20261223-A-05-02
    # 현재 데이터/모델 계약만 검색하고, 교육용 DB에서는 Exact Search를 기본으로 한다.
    with conn.transaction(),conn.cursor() as cur:
        cur.execute('SET LOCAL enable_indexscan=off')
        cur.execute('SET LOCAL enable_bitmapscan=off')
        stmt='''SELECT c.chunk_id,s.source_file,d.page_number,c.start_char,c.end_char,c.text,
                      e.embedding <=> %s::public.vector AS distance
               FROM day04_lab.chunk_embeddings e JOIN day04_lab.document_chunks c USING(chunk_id)
               JOIN day04_lab.document_records d USING(record_id) JOIN day04_lab.source_files s USING(source_sha256)
               WHERE e.model_key=%s AND e.chunk_id=ANY(%s)'''
        params=[json.dumps(q.tolist(),allow_nan=False),key,ids]
        if source_file is not None:
            stmt+=' AND s.source_file=%s'; params.append(source_file)
        stmt+=' ORDER BY distance,c.chunk_id LIMIT %s';params.append(k)
        cur.execute(stmt,params)
        cols=['chunk_id','source_file','page_number','start_char','end_char','text','distance']
        # TODO 20261223-A-05-03 · 실제 SQL 레코드를 Metadata가 포함된 dict로 변환 [필수]
        # 입력과 수행 · 조회 결과를 모두 읽고 각 행의 값과 cols를 순서대로 대응시킨 사전 목록을 hits에 넣으세요.
        # 판단 기준 · SQL 결과의 열 순서를 보존해야 본문, 출처와 거리값이 서로 바뀌지 않습니다.
        # 확인 · 검색 결과마다 distance와 문서 메타데이터가 있습니다.
        # BEGIN 20261223-A-05-03
        raise NotImplementedError("20261223-A-05-03 · 실제 SQL 레코드를 Metadata가 포함된 dict로 변환")
        # END 20261223-A-05-03
    for i,h in enumerate(hits,1):
        require(math.isfinite(h['distance']) and -1e-5<=h['distance']<=2.00001,'Cosine Distance 값 오류')
        h['rank']=i;h['model_key']=key
    if source_file is None: require(len(hits)==min(k,len(ids)),'검색 결과 개수 불일치')
    return hits

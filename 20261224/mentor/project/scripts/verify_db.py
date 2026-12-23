"""DB의 실제 상태만 검사. seed 전후를 성공으로 혼동하지 않는다."""
import os, json
import psycopg
url=os.environ['DATABASE_URL'].replace('postgresql+psycopg://','postgresql://',1)
with psycopg.connect(url) as conn:
    with conn.cursor() as cur:
        cur.execute('SET TRANSACTION READ ONLY')
        cur.execute("""SELECT (SELECT COUNT(*) FROM reports),
            (SELECT COUNT(*) FROM report_categories), (SELECT COUNT(*) FROM prompt_versions),
            (SELECT COUNT(*) FROM report_embeddings), (SELECT COUNT(*) FROM reports WHERE index_status='ready'),
            (SELECT COUNT(*) FROM report_read_view)""")
        counts=dict(zip(['reports','categories','prompt_versions','vectors','ready','view_rows'],cur.fetchone()))
        cur.execute("""SELECT COUNT(*) FROM reports r JOIN report_embeddings e USING(report_id)
            JOIN report_read_view v USING(report_id)
            WHERE r.index_status='ready' AND e.model_name='intfloat/multilingual-e5-small'
            AND e.indexed_revision=r.revision AND vector_dims(e.embedding)=384
            AND abs(vector_norm(e.embedding)-1)<0.01
            AND e.overview_hash=encode(sha256(convert_to(r.overview,'UTF8')),'hex')""")
        counts['eligible']=cur.fetchone()[0]
        cur.execute("""SELECT has_table_privilege('agent_reader','public.reports','SELECT'),
            has_table_privilege('agent_reader','public.reports','INSERT,UPDATE,DELETE,TRUNCATE')""")
        read,write=cur.fetchone()
expected=dict(reports=180,categories=6,prompt_versions=60,vectors=180,ready=180,view_rows=180,eligible=180)
print(json.dumps({"actual":counts,"expected_seed_indexed":expected,"reader_select":read,"reader_write":write},indent=2))
if counts!=expected or not read or write:raise SystemExit('DB verification failed: do not start the service')

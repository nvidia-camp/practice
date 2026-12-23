"""관리자 자격증명은 초기화 컨테이너에서만 사용. Agent는 SELECT만 허용."""
import os
import psycopg
from psycopg import sql
url=os.environ['DATABASE_URL'].replace('postgresql+psycopg://','postgresql://',1)
pwd=os.environ['READER_PASSWORD']
with psycopg.connect(url) as c:
    with c.cursor() as cur:
        cur.execute("SELECT current_database()")
        if cur.fetchone()[0]!='report_agent_lab':raise RuntimeError('wrong database')
        cur.execute("SELECT 1 FROM pg_roles WHERE rolname='agent_reader'")
        if cur.fetchone() is None:cur.execute("CREATE ROLE agent_reader LOGIN")
        cur.execute(sql.SQL("ALTER ROLE agent_reader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD {} ").format(sql.Literal(pwd)))
        cur.execute("ALTER ROLE agent_reader SET default_transaction_read_only=on")
        cur.execute("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
        cur.execute("GRANT CONNECT ON DATABASE report_agent_lab TO agent_reader")
        cur.execute("GRANT USAGE ON SCHEMA public TO agent_reader")
        cur.execute("REVOKE ALL ON ALL TABLES IN SCHEMA public FROM agent_reader")
        cur.execute("GRANT SELECT ON ALL TABLES IN SCHEMA public TO agent_reader")
print('Read-only lab role configured.')

-- 관리자: day04_etl DB에 연결하여 실행. 서버에 pgvector가 먼저 설치되어 있어야 함.
DO $$ BEGIN IF current_database() <> 'day04_etl' THEN RAISE EXCEPTION 'day04_etl DB required'; END IF; END $$;
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;

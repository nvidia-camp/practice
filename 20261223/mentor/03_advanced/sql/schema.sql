-- 관리자는 별도 day04_etl DB에서 먼저 CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public 실행.
-- 기존 서비스 DB 사용 금지. pgAdmin에서 연결 DB를 확인하고 실행한다.
BEGIN;
DO $$ BEGIN
 IF current_database() <> 'day04_etl' THEN RAISE EXCEPTION 'day04_etl DB required'; END IF;
END $$;
CREATE SCHEMA IF NOT EXISTS day04_lab;
CREATE TABLE IF NOT EXISTS day04_lab.source_files (
 source_sha256 TEXT PRIMARY KEY CHECK(length(source_sha256)=64),
 source_file TEXT NOT NULL, source_url TEXT NOT NULL, license TEXT NOT NULL,
 kind TEXT NOT NULL, payload_sha256 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS day04_lab.iris_records (
 record_id TEXT PRIMARY KEY, source_sha256 TEXT NOT NULL REFERENCES day04_lab.source_files,
 rules_version TEXT NOT NULL, schema_sha256 TEXT NOT NULL,
 sample_id INTEGER NOT NULL CHECK(sample_id>0),
 sepal_length_cm DOUBLE PRECISION NOT NULL CHECK(sepal_length_cm>0 AND sepal_length_cm<'Infinity'::double precision),
 sepal_width_cm DOUBLE PRECISION NOT NULL CHECK(sepal_width_cm>0 AND sepal_width_cm<'Infinity'::double precision),
 petal_length_cm DOUBLE PRECISION NOT NULL CHECK(petal_length_cm>0 AND petal_length_cm<'Infinity'::double precision),
 petal_width_cm DOUBLE PRECISION NOT NULL CHECK(petal_width_cm>0 AND petal_width_cm<'Infinity'::double precision),
 petal_area_proxy DOUBLE PRECISION NOT NULL CHECK(petal_area_proxy>0 AND petal_area_proxy<'Infinity'::double precision),
 petal_ratio DOUBLE PRECISION NOT NULL CHECK(petal_ratio>0 AND petal_ratio<'Infinity'::double precision),
 target SMALLINT NOT NULL CHECK(target IN (0,1,2)), species TEXT NOT NULL,
 payload_sha256 TEXT NOT NULL,
 UNIQUE(source_sha256,rules_version,schema_sha256,sample_id),
 CHECK((target=0 AND species='setosa') OR (target=1 AND species='versicolor') OR (target=2 AND species='virginica'))
);
-- 자율 정형 입력: 별도 Mapping 계약으로만 사용. Iris 테이블과 섞지 않는다.
CREATE TABLE IF NOT EXISTS day04_lab.structured_records (
 record_id TEXT PRIMARY KEY, source_sha256 TEXT NOT NULL REFERENCES day04_lab.source_files,
 rules_version TEXT NOT NULL, schema_sha256 TEXT NOT NULL, mapping_sha256 TEXT NOT NULL,
 values_json JSONB NOT NULL CHECK(jsonb_typeof(values_json)='object'), payload_sha256 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS day04_lab.document_records (
 record_id TEXT PRIMARY KEY, source_sha256 TEXT NOT NULL REFERENCES day04_lab.source_files,
 page_number INTEGER CHECK(page_number>0), content_type TEXT NOT NULL,
 text TEXT NOT NULL CHECK(length(btrim(text))>0), metadata JSONB NOT NULL,
 payload_sha256 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS day04_lab.document_chunks (
 chunk_id TEXT PRIMARY KEY, record_id TEXT NOT NULL REFERENCES day04_lab.document_records,
 source_chunk_id TEXT NOT NULL, start_char INTEGER NOT NULL CHECK(start_char>=0),
 end_char INTEGER NOT NULL CHECK(end_char>start_char), chunk_size INTEGER NOT NULL CHECK(chunk_size>0),
 overlap INTEGER NOT NULL CHECK(overlap>=0 AND overlap<chunk_size),
 text TEXT NOT NULL CHECK(length(btrim(text))>0), payload_sha256 TEXT NOT NULL,
 CHECK(end_char-start_char=char_length(text)), CHECK(char_length(text)<=chunk_size)
);
CREATE TABLE IF NOT EXISTS day04_lab.pdf_table_rows (
 table_row_id TEXT PRIMARY KEY, source_sha256 TEXT NOT NULL REFERENCES day04_lab.source_files,
 page_number INTEGER NOT NULL, row_number INTEGER NOT NULL,
 biber_version TEXT NOT NULL, biblatex_version TEXT NOT NULL, payload_sha256 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS day04_lab.excel_records (
 excel_id TEXT PRIMARY KEY, source_sha256 TEXT NOT NULL REFERENCES day04_lab.source_files,
 sheet TEXT NOT NULL, excel_row INTEGER NOT NULL, values_json JSONB NOT NULL, payload_sha256 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS day04_lab.image_assets (
 asset_id TEXT PRIMARY KEY, source_sha256 TEXT NOT NULL REFERENCES day04_lab.source_files,
 relative_path TEXT NOT NULL, output_sha256 TEXT NOT NULL, shape JSONB NOT NULL,
 label TEXT NOT NULL, review_status TEXT NOT NULL, payload_sha256 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS day04_lab.embedding_models (
 model_key TEXT PRIMARY KEY, contract JSONB NOT NULL
);
CREATE TABLE IF NOT EXISTS day04_lab.chunk_embeddings (
 chunk_id TEXT NOT NULL REFERENCES day04_lab.document_chunks,
 model_key TEXT NOT NULL REFERENCES day04_lab.embedding_models,
 embedding public.vector(384) NOT NULL,
 PRIMARY KEY(chunk_id,model_key)
);
CREATE TABLE IF NOT EXISTS day04_lab.etl_runs (
 run_id TEXT PRIMARY KEY, phase TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('running','completed','failed')),
 started_at TIMESTAMPTZ NOT NULL DEFAULT now(), finished_at TIMESTAMPTZ,
 quality_status TEXT NOT NULL DEFAULT 'review_required' CHECK(quality_status='review_required')
);
CREATE TABLE IF NOT EXISTS day04_lab.etl_run_items (
 run_id TEXT NOT NULL REFERENCES day04_lab.etl_runs, table_name TEXT NOT NULL,
 attempted INTEGER NOT NULL CHECK(attempted>=0), inserted INTEGER NOT NULL CHECK(inserted>=0), skipped INTEGER NOT NULL CHECK(skipped>=0),
 PRIMARY KEY(run_id,table_name), CHECK(attempted=inserted+skipped)
);
CREATE TABLE IF NOT EXISTS day04_lab.etl_errors (
 error_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 run_id TEXT NOT NULL REFERENCES day04_lab.etl_runs, phase TEXT NOT NULL,
 error_code TEXT NOT NULL, created_at TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX IF NOT EXISTS day04_chunks_record_idx ON day04_lab.document_chunks(record_id);
CREATE INDEX IF NOT EXISTS day04_embeddings_model_idx ON day04_lab.chunk_embeddings(model_key);
COMMIT;

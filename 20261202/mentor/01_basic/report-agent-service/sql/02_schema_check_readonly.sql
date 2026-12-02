-- pgAdmin Query Tool에서 기존 DB 구조 확인. DDL/INSERT/UPDATE/DELETE 없음.
BEGIN READ ONLY;
SELECT current_database();
SELECT table_name,column_name,data_type,is_nullable,column_default,is_identity FROM information_schema.columns
WHERE table_schema='public' AND table_name IN ('reports','report_categories','report_embeddings','experiment_reports','daily_work_reports','research_plans','data_processing_reports','prompt_reports','prompt_versions','meeting_minutes','report_read_view') ORDER BY table_name,ordinal_position;
SELECT conrelid::regclass AS child,confrelid::regclass AS parent,pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE contype='f' AND connamespace='public'::regnamespace ORDER BY conrelid::regclass::text;
ROLLBACK;

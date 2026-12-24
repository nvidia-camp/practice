\set ON_ERROR_STOP on
GRANT USAGE ON SCHEMA public TO d05_writer;
GRANT SELECT ON report_categories, reports, report_read_view, daily_work_reports, report_embeddings TO d05_writer;
GRANT INSERT ON reports, daily_work_reports, report_embeddings TO d05_writer;
GRANT UPDATE (index_status) ON reports TO d05_writer;
GRANT USAGE, SELECT ON SEQUENCE reports_report_id_seq TO d05_writer;

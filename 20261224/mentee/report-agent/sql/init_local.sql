\set ON_ERROR_STOP on
\encoding UTF8
SELECT current_database()='report_local' AND to_regclass('public.reports') IS NULL AND
 NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='d05_writer') AS safe \gset
\if :safe
\else
  \echo 'Stop: use a new report_local and an unused d05_writer role.'
  SELECT 1/0;
\endif
BEGIN;
CREATE ROLE d05_writer LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
\if :{?test_password}
 ALTER ROLE d05_writer PASSWORD :'test_password';
\else
 \password d05_writer
\endif
\ir schema.sql
\ir grants.sql
COMMIT;

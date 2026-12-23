-- pgAdmin Query Tool에서 실습 결과물을 눈으로 확인하는 조회 모음 (읽기 전용).
-- 연결 DB: day04_etl. 보고 싶은 블록만 드래그해서 선택한 뒤 실행(F5)하세요.
-- 전체를 한 번에 실행하면 마지막 결과만 보입니다.
-- 1교시는 DB에 쓰지 않으므로 여기서 볼 결과가 없습니다(01_etl_design/outputs의 input_audit.json 확인).

------------------------------------------------------------
-- [2교시] pgvector 등록과 테이블 13개
-- 기대: vector 0.8.7 / public, 테이블 13개
------------------------------------------------------------
SELECT extname, extversion, extnamespace::regnamespace AS schema
FROM pg_extension WHERE extname = 'vector';

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'day04_lab'
ORDER BY table_name;

------------------------------------------------------------
-- [3교시] 관계형 적재 결과: 테이블별 행 수
-- 기대: source_files 6, iris 150, structured 13,611, 문서 59, 청크 427,
--       PDF 표 41, Excel 150, 이미지 1
------------------------------------------------------------
SELECT 'source_files' AS table_name, count(*) AS rows FROM day04_lab.source_files
UNION ALL SELECT 'iris_records',       count(*) FROM day04_lab.iris_records
UNION ALL SELECT 'structured_records', count(*) FROM day04_lab.structured_records
UNION ALL SELECT 'document_records',   count(*) FROM day04_lab.document_records
UNION ALL SELECT 'document_chunks',    count(*) FROM day04_lab.document_chunks
UNION ALL SELECT 'pdf_table_rows',     count(*) FROM day04_lab.pdf_table_rows
UNION ALL SELECT 'excel_records',      count(*) FROM day04_lab.excel_records
UNION ALL SELECT 'image_assets',       count(*) FROM day04_lab.image_assets
UNION ALL SELECT 'chunk_embeddings',   count(*) FROM day04_lab.chunk_embeddings;

-- 원천 파일 6개: 어떤 파일이 들어왔는지
SELECT source_file, kind, license, left(source_sha256, 12) AS sha256
FROM day04_lab.source_files
ORDER BY kind, source_file;

-- Iris 품종별 행 수 (기대: 50 / 50 / 50)
SELECT species, count(*) FROM day04_lab.iris_records GROUP BY species ORDER BY species;

-- Dry Bean 품종 7개와 행 수 (기대: 합계 13,611)
SELECT values_json->>'Class' AS class, count(*) AS rows
FROM day04_lab.structured_records
GROUP BY 1 ORDER BY 2 DESC;

-- Dry Bean 실제 행 몇 개 보기 (측정값 16개 + sample_id + Class가 JSONB로 저장됨)
SELECT record_id, values_json
FROM day04_lab.structured_records
ORDER BY (values_json->>'sample_id')::int
LIMIT 5;

-- 문서 청크 몇 개 보기: 어떤 파일의 몇 페이지, 몇 번째 글자 구간인지
SELECT s.source_file, d.page_number, c.start_char, c.end_char, left(c.text, 80) AS text_preview
FROM day04_lab.document_chunks c
JOIN day04_lab.document_records d USING(record_id)
JOIN day04_lab.source_files s USING(source_sha256)
ORDER BY s.source_file, d.page_number, c.start_char
LIMIT 10;

------------------------------------------------------------
-- [5교시] 벡터 적재 결과
-- 기대: 427개, 차원 384, 길이(norm) 1.0, 벡터 없는 청크 0개
------------------------------------------------------------
SELECT count(*) AS vectors,
       min(vector_dims(embedding)) AS min_dim, max(vector_dims(embedding)) AS max_dim,
       round(min(vector_norm(embedding))::numeric, 4) AS min_norm,
       round(max(vector_norm(embedding))::numeric, 4) AS max_norm
FROM day04_lab.chunk_embeddings;

-- 사용한 모델 계약 (model_key가 모델·revision·차원을 묶은 해시)
SELECT left(model_key, 12) AS model_key, contract->>'model_id' AS model,
       contract->>'revision' AS revision, contract->>'dimension' AS dim,
       contract->>'passage_prefix' AS passage_prefix, contract->>'query_prefix' AS query_prefix
FROM day04_lab.embedding_models;

SELECT count(*) AS chunks_without_vector
FROM day04_lab.document_chunks c
LEFT JOIN day04_lab.chunk_embeddings e USING(chunk_id)
WHERE e.chunk_id IS NULL;

-- 벡터 일부 보기 (앞 5개 값)
SELECT left(chunk_id, 12) AS chunk_id, (embedding::real[])[1:5] AS first_5_values
FROM day04_lab.chunk_embeddings
LIMIT 3;

-- 유사 검색은 search_pgadmin.sql 사용

------------------------------------------------------------
-- [6교시] 증분 적재·멱등성: 실행 이력
-- 기대: 첫 실행만 inserted > 0, 이후 재실행은 inserted 0 (attempted = skipped)
------------------------------------------------------------
SELECT r.started_at, r.phase, r.status,
       sum(i.attempted) AS attempted, sum(i.inserted) AS inserted, sum(i.skipped) AS skipped
FROM day04_lab.etl_runs r
JOIN day04_lab.etl_run_items i USING(run_id)
GROUP BY r.run_id, r.started_at, r.phase, r.status
ORDER BY r.started_at;

-- 실행별·테이블별 상세
SELECT r.started_at, r.phase, i.table_name, i.attempted, i.inserted, i.skipped
FROM day04_lab.etl_run_items i
JOIN day04_lab.etl_runs r USING(run_id)
ORDER BY r.started_at, i.table_name;

------------------------------------------------------------
-- [7교시] 품질 검증
-- 기대: 모든 값 0, Dry Bean 중복 묶음 68개·충돌 0개
------------------------------------------------------------
-- 부모 없는 행(FK 끊김) 확인
SELECT 'iris → source_files' AS check_name, count(*) AS bad FROM day04_lab.iris_records x
  LEFT JOIN day04_lab.source_files s USING(source_sha256) WHERE s.source_sha256 IS NULL
UNION ALL SELECT 'structured → source_files', count(*) FROM day04_lab.structured_records x
  LEFT JOIN day04_lab.source_files s USING(source_sha256) WHERE s.source_sha256 IS NULL
UNION ALL SELECT 'chunks → documents', count(*) FROM day04_lab.document_chunks x
  LEFT JOIN day04_lab.document_records d USING(record_id) WHERE d.record_id IS NULL
UNION ALL SELECT 'chunk offset ≠ text length', count(*) FROM day04_lab.document_chunks
  WHERE end_char - start_char <> char_length(text)
UNION ALL SELECT 'etl_errors', count(*) FROM day04_lab.etl_errors;

-- Dry Bean 중복 측정값과 품종 충돌 (verify_drybean.sql과 같은 기준)
SELECT count(*) AS duplicate_groups, sum(n) AS rows_in_groups, sum(n - 1) AS excess,
       count(*) FILTER (WHERE labels > 1) AS conflicts
FROM (
  SELECT count(*) AS n, count(DISTINCT values_json->>'Class') AS labels
  FROM day04_lab.structured_records
  GROUP BY values_json - 'sample_id' - 'Class'
  HAVING count(*) > 1
) AS dup;

------------------------------------------------------------
-- [8교시] 통합 실행 최종 상태
-- 기대: 모두 completed / review_required (자동 승인하지 않음)
------------------------------------------------------------
SELECT status, quality_status, count(*) AS runs, min(started_at) AS first_run, max(finished_at) AS last_run
FROM day04_lab.etl_runs
GROUP BY status, quality_status;
-- 12/28 인계 파일(dry_bean.csv 13,543행)은 DB가 아니라
-- 08_etl_pipeline/outputs/<latest_attempt.json의 folder>/export_review/day28/ 에 있습니다.

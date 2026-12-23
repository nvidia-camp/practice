-- pgAdmin에서 조회 전용. 전체 누적 행 수이므로 이전 실습/자율 입력이 있으면 다를 수 있다.
SELECT count(*) FROM day04_lab.iris_records;
SELECT species,count(*) FROM day04_lab.iris_records GROUP BY species ORDER BY species;
SELECT count(*) FROM day04_lab.document_records;
SELECT count(*) FROM day04_lab.document_chunks;
SELECT count(*) FROM day04_lab.chunk_embeddings;
SELECT * FROM day04_lab.etl_runs ORDER BY started_at DESC LIMIT 10;
SELECT i.* FROM day04_lab.etl_run_items i JOIN day04_lab.etl_runs r USING(run_id) ORDER BY r.started_at DESC,i.table_name;
SELECT c.chunk_id FROM day04_lab.document_chunks c LEFT JOIN day04_lab.document_records d USING(record_id) WHERE d.record_id IS NULL;
SELECT chunk_id,model_key FROM day04_lab.chunk_embeddings WHERE public.vector_dims(embedding)<>384 OR abs(public.vector_norm(embedding)-1)>0.0001;

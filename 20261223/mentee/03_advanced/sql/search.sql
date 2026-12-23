-- 설명용 파라미터 SQL: Python search_documents.py가 E5의 실제 query vector와 model_key를 바인딩한다.
-- pgAdmin에서 이 파일의 %s를 그대로 실행하면 문법 오류가 난다. Python 경로로 실행.
SELECT c.chunk_id,s.source_file,d.page_number,c.start_char,c.end_char,c.text,e.embedding <=> %s::public.vector AS distance
FROM day04_lab.chunk_embeddings e JOIN day04_lab.document_chunks c USING(chunk_id)
JOIN day04_lab.document_records d USING(record_id) JOIN day04_lab.source_files s USING(source_sha256)
WHERE e.model_key=%s AND e.chunk_id=ANY(%s) ORDER BY distance,c.chunk_id LIMIT %s;

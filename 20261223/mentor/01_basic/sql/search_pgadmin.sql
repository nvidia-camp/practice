-- pgAdmin용 유사 청크 검색 (조회 전용). search.sql의 %s 대신 저장된 청크 벡터를 질의로 쓴다.
-- 연결 DB: day04_etl. 5교시 `python day04_demo.py embedding` 실행 후에 결과가 나온다(그 전에는 0행).
-- 사용법: 아래 keyword만 바꿔 실행. 이 단어가 들어간 첫 청크를 질의로 삼아 비슷한 청크 5개를 찾는다.
--         keyword를 ''로 두면 첫 번째 청크를 질의로 쓴다.
WITH params AS (
    SELECT 'nginx'::text AS keyword, 5 AS top_k
),
query_vector AS (
    SELECT e.chunk_id, e.model_key, e.embedding, c.text AS query_text
    FROM day04_lab.chunk_embeddings e
    JOIN day04_lab.document_chunks c ON e.chunk_id = c.chunk_id
    CROSS JOIN params p
    WHERE c.text ILIKE '%' || p.keyword || '%'
    ORDER BY e.model_key, e.chunk_id
    LIMIT 1
)
SELECT
    left(q.query_text, 60)                       AS query_chunk,
    c.chunk_id,
    s.source_file,
    d.page_number,
    c.start_char,
    c.end_char,
    left(c.text, 120)                            AS text_preview,
    round((e.embedding <=> q.embedding)::numeric, 4)     AS distance,
    round((1 - (e.embedding <=> q.embedding))::numeric, 4) AS similarity
FROM day04_lab.chunk_embeddings e
JOIN query_vector q             ON e.model_key = q.model_key
JOIN day04_lab.document_chunks c  ON e.chunk_id = c.chunk_id
JOIN day04_lab.document_records d ON c.record_id = d.record_id
JOIN day04_lab.source_files s     ON d.source_sha256 = s.source_sha256
WHERE e.chunk_id <> q.chunk_id
ORDER BY distance, c.chunk_id
LIMIT (SELECT top_k FROM params);

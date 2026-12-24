SELECT current_database() AS db_name, count(*) AS total
FROM report_read_view;

SELECT v.report_id, v.title, v.author, v.content, v.index_status,
       (e.report_id IS NOT NULL) AS has_vector
FROM report_read_view AS v
LEFT JOIN report_embeddings AS e ON e.report_id = v.report_id
WHERE v.title = 'LOCAL-07-01' AND v.author = 'peer07'
ORDER BY v.report_id DESC;

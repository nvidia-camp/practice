-- 현재 입력 버전의 해시와 일치하는 결과를 선택하세요. 조회 전용입니다.
SELECT rules_version, schema_sha256, mapping_sha256,
       count(*) AS total, count(DISTINCT values_json->>'sample_id') AS ids,
       count(DISTINCT values_json->>'Class') AS classes
FROM day04_lab.structured_records
WHERE source_sha256 = 'a9efa69741c6c5d95167c962a13da23a456f7e940402a5add12639790e01f714'
GROUP BY rules_version, schema_sha256, mapping_sha256;

-- 같은 버전 안에서 측정값 16개가 같은 묶음만 대조합니다.
SELECT rules_version, schema_sha256, mapping_sha256, count(*) AS groups,
       sum(n) AS candidates, sum(n - 1) AS excess,
       count(*) FILTER (WHERE labels > 1) AS conflicts
FROM (
  SELECT rules_version, schema_sha256, mapping_sha256, count(*) AS n,
         count(DISTINCT values_json->>'Class') AS labels
  FROM day04_lab.structured_records
  WHERE source_sha256 = 'a9efa69741c6c5d95167c962a13da23a456f7e940402a5add12639790e01f714'
  GROUP BY rules_version, schema_sha256, mapping_sha256, values_json - 'sample_id' - 'Class'
  HAVING count(*) > 1
) AS pairs
GROUP BY rules_version, schema_sha256, mapping_sha256;

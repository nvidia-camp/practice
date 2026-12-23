# 선택 · ANN 설계 비교 (기본 실습 필수 아님)
현재 입력 427개는 Exact Search로 충분히 검증 가능하다. HNSW/IVFFlat은 대규모 검색에서 지연과 Recall의 절충을 한다.
- 실험용 별도 DB/Schema에서만 CREATE INDEX ... USING hnsw (embedding vector_cosine_ops) 등을 검토.
- 동일 모델·질의·Top-K에서 Exact를 기준으로 ANN의 Recall@K와 반복 지연을 비교.
- 이번 기본 프로젝트는 기존 인덱스를 삭제하거나 수정하지 않으며 ANN 속도 향상을 측정한 것으로 표시하지 않는다.

# 03_advanced · 강사용 · 정답과 단계별 해설 44개

번호는 날짜, 선택 난이도, 교시, 해당 교시의 문제 순서로 구성됩니다. 한 난이도만 진행합니다.

## 1교시 · ETL 설계 및 입력 확인

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-01-01 | `01_etl_design/extractor.py` | CSV 레코드 개수 반환 · path의 CSV에서 머리글을 제외한 데이터 행 수를 정수로 반환하세요. |
| 20261223-A-01-02 | `01_etl_design/extractor.py` | JSONL의 Chunk 개수 계산 · u 아래 chunks.jsonl을 읽고 전체 레코드 수를 count에 넣으세요. |
| 20261223-A-01-03 | `01_etl_design/extractor.py` | Day03 Manifest의 outputs 해시 전체 검사 · check_hashes로 u 아래 파일과 um의 outputs 해시 목록을 대조하세요. |
| 20261223-A-01-04 | `01_etl_design/extractor.py` | 수집 성공 파일의 SHA-256 비교 · p가 실제 파일이고 sha로 계산한 해시와 item의 sha256이 같은지 require로 검사하세요. |
| 20261223-A-01-05 | `01_etl_design/extractor.py` | 기술검사 실패 입력 차단 · uq의 trace_errors와 empty_chunks가 0이고 raw_unchanged가 참인지 require로 확인하세요. |
| 20261223-A-01-06 | `01_etl_design/bean_input.py` | 원본 보존과 전달 열 수 검사 · sm의 input_rows와 processed_rows가 모두 13,611이고 processed_columns가 18인지 require로 확인하세요. |

## 2교시 · PostgreSQL·pgvector·Schema

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-02-01 | `common/database.py` | 현재 연결된 DB가 day04_etl인지 검사 · 쿼리 결과 db가 교육용 이름 day04_etl과 같은지 require로 확인하세요. |
| 20261223-A-02-02 | `common/database.py` | 조회 결과의 테이블 이름 집합 만들기 · inventory의 각 행에서 table 항목만 뽑아 이름 집합 names를 만드세요. |

## 3교시 · Extract·Transform·관계형 적재

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-03-01 | `03_relational_loading/transformer.py` | 실제 CSV 레코드 수 확인 · raw의 행 수가 양수이면서 sm의 processed_rows와 같은지 require로 확인하세요. |
| 20261223-A-03-02 | `03_relational_loading/transformer.py` | 수치형 Feature 변환 · FEATURES의 각 이름을 키로, r에서 해당 값을 실수로 변환한 값을 항목으로 두는 사전 x를 만드세요. |
| 20261223-A-03-03 | `03_relational_loading/transformer.py` | 적재용 레코드에 내용 해시 추가 · vals에 row_with_hash를 적용한 레코드 한 개를 rows의 iris_records 목록 끝에 추가하세요. |
| 20261223-A-03-04 | `03_relational_loading/relational_loader.py` | 실제 RETURNING 행이 있을 때만 신규 1건 추가 · RETURNING의 다음 행을 한 번만 읽고 반환 행이 있으면 inserted에 1을 누적하세요. |
| 20261223-A-03-05 | `03_relational_loading/relational_loader.py` | 각 테이블의 적재 함수 연결 · 현재 cur, table, rows의 해당 목록과 level을 insert_rows에 전달해 통계를 stats의 테이블별 항목으로 저장하세요. |
| 20261223-A-03-06 | `03_relational_loading/transformer.py` | 유한한 양수 검사 · x의 모든 값이 유한하고 양수인지 require로 확인하세요. |
| 20261223-A-03-07 | `03_relational_loading/relational_loader.py` | 다중 VALUES SQL 조립 (제공 placeholder 재사용) · sql.SQL과 format으로 target, cols를 지정한 INSERT를 만들고 batch 길이만큼의 placeholders를 쉼표로 연결한 뒤 conflict까지 붙여 stmt에 담으세요. |
| 20261223-A-03-08 | `03_relational_loading/relational_loader.py` | Batch RETURNING 행 수 합산 · 현재 배치에서 cur.fetchall로 받은 실제 반환 행 수를 inserted에 누적하세요. |
| 20261223-A-03-09 | `03_relational_loading/transformer.py` | 별도 Mapping의 필드 계약 검사 · 현재 row와 fields에서 키 집합을 만들어 정확히 같은지 require로 비교하세요. |
| 20261223-A-03-10 | `03_relational_loading/transformer.py` | 원문과 Chunk offset 대응 확인 · ch와 d의 source_sha256 일치, 문자 범위 0 ≤ a < b ≤ 원문 길이, 슬라이스와 text 일치, 공백 외 내용 존재를 require로 확인하세요. |
| 20261223-A-03-11 | `03_relational_loading/relational_loader.py` | Staging의 컬럼을 대상 테이블로 옮기고 충돌은 생략 · cur.execute로 stage의 cols를 SELECT하여 target의 같은 열에 삽입하세요. sql.SQL과 format을 사용하고 WHERE TRUE 다음에 conflict를 붙이세요. |
| 20261223-A-03-12 | `03_relational_loading/relational_loader.py` | COMMIT 전 실제 저장값 재검증 · module로 7교시 validator를 가져와 verify_db에 conn과 rows를 전달하세요. |
| 20261223-A-03-13 | `03_relational_loading/bean_mapping.py` | 측정값 16개 순서 고정 · 매핑된 행 v에서 fields에 적힌 순서대로 16개 측정값만 읽어 튜플로 반환하세요. |

## 4교시 · E5 Embedding

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-04-01 | `04_embedding/embedding.py` | 문서/질의 접두어 붙이기 · 각 texts 항목 앞에 prefix를 한 번 붙여 순서대로 inputs 목록을 만드세요. |
| 20261223-A-04-02 | `04_embedding/embedding.py` | 실제 Encoder 호출 및 float32 변환 · model.encode에 inputs, batch_size와 정규화 옵션을 주고 진행 표시를 끄세요. 반환값을 NumPy float32 배열 x로 바꾸세요. |
| 20261223-A-04-03 | `04_embedding/embedding.py` | 각 벡터의 L2 길이 계산 · x에서 각각의 행별 L2 길이를 계산해 1차원 배열 norms에 담으세요. |
| 20261223-A-04-04 | `04_embedding/embedding.py` | 자르지 않은 Token 길이 확인 · 접두어가 포함된 t를 model.tokenizer로 처리하세요. 특수 토큰은 포함하고 잘라내기는 끈 뒤 input_ids의 길이를 count에 넣으세요. |
| 20261223-A-04-05 | `04_embedding/embedding.py` | 실제 모델 계약의 안정적 Key 계산 · contract 전체를 digest 함수에 전달해 모델 식별자 key를 구하세요. |
| 20261223-A-04-06 | `04_embedding/embedding.py` | 캐시의 commit revision 검증 · re.fullmatch로 rev가 소문자 16진수 40자리인지 require로 확인하세요. |

## 5교시 · Vector 적재 및 검색

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-05-01 | `05_vector_loading/vector_loader.py` | 이미 저장된 Chunk는 인코딩 대상에서 제외 · rows의 document_chunks를 원래 순서로 순회하면서 chunk_id가 seen에 없는 항목만 pending에 넣으세요. |
| 20261223-A-05-02 | `05_vector_loading/vector_loader.py` | 검색 질의를 query: 접두어로 인코딩 · 질의 query 한 개를 목록으로 만들어 enc.encode에 model과 계약의 query_prefix를 함께 주고 첫 벡터를 q로 꺼내세요. |
| 20261223-A-05-03 | `05_vector_loading/vector_loader.py` | 실제 SQL 레코드를 Metadata가 포함된 dict로 변환 · 조회 결과를 모두 읽고 각 행의 값과 cols를 순서대로 대응시킨 사전 목록을 hits에 넣으세요. |
| 20261223-A-05-04 | `05_vector_loading/vector_loader.py` | 인코딩 결과와 신규 입력 수 대조 · vectors의 행 수와 pending의 개수가 같은지 require로 확인하세요. |

## 6교시 · 증분 적재·멱등성

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-06-01 | `06_incremental_loading/incremental_loader.py` | 아직 보지 않은 신규 Key 집합 · 이번 ids에서 중복을 없앤 뒤 이미 처리한 seen을 제외한 집합을 new에 넣으세요. |
| 20261223-A-06-02 | `06_incremental_loading/incremental_loader.py` | 동일 입력에서 모든 신규 수가 0인지 검사 · rel의 stats 내 모든 표에서 inserted가 0이고 attempted가 skipped와 같은지 require로 확인하세요. |
| 20261223-A-06-03 | `06_incremental_loading/incremental_loader.py` | 실제 SQL 수치와 파일 기반 계획 대조 · 실제 SQL과 파일 계획을 순서대로 짝지어 신규·생략·최종 누적 건수가 모두 같은지 require로 확인하세요. |
| 20261223-A-06-04 | `06_incremental_loading/incremental_loader.py` | 변경된 원천/규칙/모델 계약 항목 감지 · 원천 해시·규칙 버전·스키마 해시·청크 계약·모델 키 중 old와 new의 값이 달라진 키만 changes 집합에 모으세요. |

## 7교시 · 품질검증 및 Rollback

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-07-01 | `07_pipeline_validation/validator.py` | 실제 매핑 건수와 입력 검증 결과 비교 · 계산한 counts 사전과 audit에 기록된 counts 사전이 같은지 require로 확인하세요. |
| 20261223-A-07-02 | `07_pipeline_validation/validator.py` | 실패 후 부모·자식 변경이 모두 취소되었는지 확인 · rejected가 참이고 after와 children이 모두 0인지 require로 검사하세요. |
| 20261223-A-07-03 | `07_pipeline_validation/validator.py` | 원문 부분 문자열 대조 · d의 text를 c의 start_char부터 end_char 직전까지 잘라 c의 text와 같은지 require로 검증하세요. |
| 20261223-A-07-04 | `07_pipeline_validation/validator.py` | 예상한 FK 위반을 구분해 기록 · 예상한 ForeignKeyViolation을 잡은 위치에서 rejected를 참으로 바꾸세요. |
| 20261223-A-07-05 | `07_pipeline_validation/bean_quality.py` | 정답이 다른 동일 측정값 차단 · 같은 측정값을 가진 prev와 current의 Class가 같은지 require로 확인하세요. |

## 8교시 · 통합 ETL 프로젝트

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-08-01 | `08_etl_pipeline/pipeline.py` | 앞서 완성한 관계형 Loader 호출 · loader.load_relational에 conn, rows, 설정의 level을 순서대로 주고 반환값을 rel에 담으세요. |
| 20261223-A-08-02 | `08_etl_pipeline/pipeline.py` | 실제 모델과 앞 교시 Vector Loader 연결 · vec.load_embeddings에 conn, rows, model, contract, key와 설정의 batch_size를 주고 반환값을 embedding에 담으세요. |
| 20261223-A-08-03 | `08_etl_pipeline/pipeline.py` | 최종 전달 파일을 Manifest와 다시 대조 · check_hashes로 folder의 실제 파일과 m의 files 목록을 다시 대조하세요. |
| 20261223-A-08-04 | `08_etl_pipeline/bean_export.py` | 학습용 사본의 머리글 작성 · fields의 순서를 유지한 새 목록 맨 뒤에 target을 추가해 반환하세요. 입력 목록은 수정하지 마세요. |


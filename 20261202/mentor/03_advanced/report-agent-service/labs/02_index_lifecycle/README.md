# 실습 02 · Document Lifecycle & Vector Indexing
심화 / mentor 정답

6종 CRUD 및 Prompt 불변 버전, 동시 수정과 검증 경계를 확인한다.

## 개념과 파일 연결
`POST /reports/{id}/index` → `ReportService.index` → `ReportRepository.index_target` → `E5.encode_passage` → `store_vector`. 기존 검색은 `E5.encode(query)`의 `query:`를 사용하고, 저장 문서는 `passage:`를 사용한다. 기존 multilingual-e5-small 384차원 모델을 동일 Runtime에서 재사용한다.

## 수행
1. `report_steps.py`의 D33-B03(passage_text)를 구현한다. 응용/심화는 D33-A02(overview_digest)와 D33-A03(vector_literal), 심화는 D33-H01(same_document)도 구현한다.
2. 신규 등록 → `pending`, `embedding_fresh=false` → 인덱싱 → `ready`, `embedding_fresh=true` → 수정(Revision +1, pending) → 재인덱싱을 확인한다.
3. `FRESH` SQL의 모델명, vector_dims, vector_norm, indexed_revision, overview_hash를 읽고 왜 최신성 검사를 하는지 설명한다. GPU 실패 시 원본은 유지되며 이전에 정상인 벡터를 불필요하게 failed로 바꾸지 않는다.
4. 02 Live는 Chat LLM을 호출하지 않는다. 실제 CUDA E5로 개요를 벡터화하고 pgvector에 저장한다. `--allow-db-write`는 필요하다.

## 완료 조건
실제 신규/수정 데이터가 각각 revision=1/2로 변경되고 indexed_revision 및 hash와 일치할 때만 fresh=true이다. 테스트 종료 시 자동 생성한 보고서와 연관 행을 삭제한다.

## 실행 명령 (프로젝트 루트)
```bash
python -m tools.run_lab 02
python -m tools.run_lab 02 --live --allow-db-write
```

## 강사용 시연 포인트
정답 함수의 주석을 사용해 입력→호출→출력의 이유를 설명한다. 자동 검증이 확인한 것과 실제 브라우저 수동 확인을 구분하고, 유료 모델/DB 실패를 성공으로 강제하지 않는다.

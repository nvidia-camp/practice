# 5교시 · Vector 적재 및 검색
강의자료 v3 42~50p (실습 안내 50p) · 03_advanced

## 1. 무엇을 하는가
앞 교시 모델을 재사용하여 실제 벡터를 적재하고 검색합니다. Rank·원천·페이지·offset·거리·모델 계약 확인.


**준비**　3교시 관계형 적재와 4교시 모델 검사

**결과 해석**　문서 청크 427개와 모델 키를 연결합니다. 검색 결과의 출처, 위치, 거리를 함께 봅니다. 같은 모델은 두 정형 설정에서 벡터를 재사용합니다.

**자주 틀리는 부분**　새로 만든 벡터 수만 보지 마세요. 기존 데이터가 있으면 신규 0건일 수 있습니다. 현재 모델 키 기준으로 조회합니다.

## 2. 코딩 실습

아래 번호의 TODO를 찾아 지시문을 읽고, 같은 번호의 BEGIN과 END 사이만 구현합니다.

| ID | 파일 | 수행할 작업 |
|---|---|---|
| 20261223-A-05-01 | `05_vector_loading/vector_loader.py` | 이미 저장된 Chunk는 인코딩 대상에서 제외 · rows의 document_chunks를 원래 순서로 순회하면서 chunk_id가 seen에 없는 항목만 pending에 넣으세요. |
| 20261223-A-05-02 | `05_vector_loading/vector_loader.py` | 검색 질의를 query: 접두어로 인코딩 · 질의 query 한 개를 목록으로 만들어 enc.encode에 model과 계약의 query_prefix를 함께 주고 첫 벡터를 q로 꺼내세요. |
| 20261223-A-05-03 | `05_vector_loading/vector_loader.py` | 실제 SQL 레코드를 Metadata가 포함된 dict로 변환 · 조회 결과를 모두 읽고 각 행의 값과 cols를 순서대로 대응시킨 사전 목록을 hits에 넣으세요. |
| 20261223-A-05-04 | `05_vector_loading/vector_loader.py` | 인코딩 결과와 신규 입력 수 대조 · vectors의 행 수와 pending의 개수가 같은지 require로 확인하세요. |


```bash
python check_progress.py --through 5
```

**기본 과제**　선택한 난이도 폴더의 Git Bash에서 실행합니다.

```bash
python day04_demo.py embedding --confirm-use-rights
python day04_demo.py search --confirm-use-rights --query "How do I configure nginx?"
```

**실환경이 준비되지 않은 경우**　현재 입력을 파일로 확인합니다. DB 적재와 임베딩은 수행하지 않습니다.

```bash
python day04_demo.py embedding --offline
```

## 3. 자동 산출물
해당 교시 폴더의 `outputs/etl_<실행ID>/`의 `etl_report.json`, vector_loading_report.json, search_results.json, figures/search_distance.png. 실제 실행 단계에 해당하는 파일만 생성됩니다. `latest_attempt.json`에서 가장 최근 시도의 상태를 확인하세요.

## 4. 문서 작성
별도 필수 문서 없음. 기존 테이블/Embedding 규격이 변경된 경우에만 해당 문서 갱신.
자동 생성 JSON·CSV·PNG는 실행 증빙입니다. 문서를 직접 작성하는 과제와 구분하세요.

## 5. 완료 확인
- [ ] 해당 TODO 완료 및 실제 필요한 실행을 확인했다.
- [ ] 파일/DB/모델 결과와 보고서의 수치·상태·실행 ID가 일치한다.
- [ ] 실제 사용 권한 및 review_required/미실행 사항을 표시했다.

`embedding` 실행의 결과 폴더에는 vector_loading_report.json이, 별도 `search` 실행 폴더에는 search_results.json이 저장됩니다. latest_attempt.json은 가장 마지막 명령만 가리킵니다. 두 폴더의 실행 ID를 기록하세요.

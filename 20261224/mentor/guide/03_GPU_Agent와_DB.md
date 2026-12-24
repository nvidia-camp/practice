# 내 Agent와 DB를 GPU 환경에 올리기

**3교시 · 30~41쪽**　실습용 DB를 새로 만들고 본인 코드로 검색할 수 있는 상태까지 준비합니다. 시간이 오래 걸리는 이미지 빌드는 멘토와 함께 먼저 시작합니다.

**두 가지 실행 경로**　처음에는 이 문서와 04번을 단계별로 수행합니다. 한 번에 구축할 때는 00~02번과 아래 세 설정을 끝낸 뒤 08번 04절의 GPU 명령을 사용합니다. 이 경우 init부터 04번의 serve까지 중복 실행하지 않습니다.

## 01　세 서비스를 먼저 이해하기

| Compose 이름 | 하는 일 | 확인할 곳 |
|---|---|---|
| `db` | SQL과 벡터를 보관하는 PostgreSQL 18 + pgvector | `compose.yaml`의 `db_data` |
| `setup` | 모델 준비, 인덱싱, 권한 검사 후 종료되는 작업 컨테이너 | `scripts`와 `bootstrap` |
| `agent` | 내 코드를 읽고 요청에 답하는 FastAPI 서비스 | `app/agent.py`와 `serve.py` |

Compose는 여러 컨테이너의 관계를 한 파일에 적는 도구입니다. 각 컨테이너에서 `localhost`는 바로 그 컨테이너 자신입니다. 따라서 Agent가 DB를 찾을 때는 Compose에 등록된 **서비스 이름**을 씁니다. 외부의 요청은 호스트 18080번 포트로 들어오고 컨테이너 안에서는 웹 요청을 받아 FastAPI에 넘기는 Uvicorn이 받습니다.

> **멘토 해설**　`03_local_device`, `03_db_host`, `04_container_port` 순서대로 `cuda:0` / `db` / `8000`입니다. 순서대로 `compose.gpu.yaml`의 DEVICE, `compose.yaml`의 DB 서비스 이름, `Dockerfile`의 EXPOSE 뒤에 있는 포트입니다. 세 값 모두 문자열로 저장합니다. 포트는 4교시 서비스 실행에 쓰이므로 지금 반영합니다.

**Windows · Git Bash**

```bash
python lab.py identity
python lab.py init gpu s07
```

`s07`은 개인 번호입니다. `.env`에는 로컬 DB 암호, 읽기 전용 계정 암호, 실습용 토큰이 자동 생성됩니다. 화면으로 출력하거나 Git에 올리지 마세요. 이미 초기화했다면 `init`을 건너뜁니다.

## 02　서비스 이미지 만들기

**Windows · Git Bash**

```bash
python lab.py build
```

도우미가 출력하는 **세 명령**을 확인합니다. `config --quiet`는 Compose 조합을 검사합니다. `build agent`는 Dockerfile에서 Python 3.13 → PyTorch → 나머지 패키지 → 본인 소스 순으로 이미지를 구성합니다. 마지막 `run`은 같은 이미지의 Python으로 작은 계산을 수행합니다.

**기대 결과**는 `device`가 `cuda:0`, `tensor`가 `[2.0, 4.0]`입니다. 이번 GPU용 예시 빌드는 PyTorch 2.7.1의 cu128을 사용합니다. 50 시리즈 GPU를 고려한 선택이며 Windows의 기존 가상환경은 그대로 둡니다. 오류가 있으면 09번으로 이동합니다.

## 03　교육용 DB를 처음 한 번만 구성

**Windows · Git Bash**

```bash
python lab.py db
python lab.py ps
```

`db` 행에서 `healthy`를 확인합니다. 새 볼륨을 처음 준비할 때만 아래 한 줄을 실행합니다. 테이블이 이미 있으면 작업이 중단됩니다.

**Windows · Git Bash**

```bash
python lab.py seed
```

`schema.sql`은 테이블과 통합 조회용 View를 만들고 `seed.sql`은 교육용 보고서 180건을 넣습니다. DB 이름은 `report_agent_lab`입니다. Compose가 DB를 만들었으므로 `00_create_database.sql`을 별도로 실행하지 않습니다. 이 시점의 `pending 180`은 정상입니다. 아직 검색용 숫자 배열을 만들지 않았습니다.

## 04　개인 프로젝트를 본래의 실행 환경에서 확인

**Windows · Git Bash**

```bash
python lab.py shell
```

이번에는 전체 패키지가 설치된 이미지에서 임시 셸을 엽니다. `/app/app`에 호스트의 개인 소스가 읽기 전용으로 연결됩니다. `/app/bootstrap/app`은 DB 초기화에 쓰는 별도 코드입니다.

**컨테이너 셸**

```bash
pwd
ls app
python -m pip check
python -c "from app.main import create_app; print(sorted(create_app().openapi()['paths']))"
python -c "import torch; print(torch.tensor([3],device='cuda:0')*2)"
exit
```

`/health`와 `/api/v1/agent/ask`가 보이고 Tensor가 GPU에서 계산돼야 합니다. 지금은 경로가 등록됐는지 확인한 것입니다.

## 05　모델을 준비하고 180개 보고서 인덱싱

**Windows · Git Bash**

```bash
python lab.py models
```

E5는 보고서의 개요를 384개 숫자로 표현합니다. Reranker는 질문과 검색 후보를 다시 비교해 순서를 정합니다. 모델은 처음에 외부에서 다운로드됩니다. 두 모델의 실제 추론이 끝나면 `runtime/model_contract.json`에 버전 지문인 revision이 저장됩니다. `e5_shape`가 `[1, 384]`이고 `rerank_verified`가 `true`인지 확인합니다.

**Windows · Git Bash**

```bash
python lab.py index
python lab.py reader
python lab.py verify-db
```

`index`는 DB에 개요 벡터를 연결합니다. `reader`는 Agent용 조회 계정을 만듭니다. `verify-db`는 현재 보고서와 벡터가 같은 개정본인지, 차원·내용 해시·권한이 맞는지 검사합니다.

| 정상 항목 | 기대값 |
|---|---|
| reports / vectors / ready / eligible | 각각 180 |
| categories / prompt_versions | 6 / 60 |
| reader_select / reader_write | true / false |

## 06　내 코드로 모델과 DB를 함께 검사

**Windows · Git Bash**

```bash
python lab.py probe
```

보고서 1번을 지정한 질문으로 실제 E5 인코딩 → pgvector 조회 → 재정렬을 수행합니다. `reports`가 `[1]`, `model_calls`가 `0`인지 확인합니다. LLM 답변은 4교시에 따로 검사합니다.

## 완료 확인

- [ ] GPU에서 계산하고 본인 API 경로를 확인했습니다.
- [ ] `eligible=180`이고 쓰기 권한이 없습니다.
- [ ] 조회와 재정렬이 성공했습니다. DB는 그대로 둡니다.

> **멘토 메모**　멘티들이 seed 직후 “왜 180건이 있는데 검색이 안 되죠?”라고 물으면 `pending`과 `ready`를 대조합니다. 최초 빌드·모델 다운로드는 20분을 넘길 수 있습니다. 수업 전 동일 장비에서 리허설하고 다운로드와 설치 구간을 분리하세요. 수업 중 실패를 숨기려고 다른 사람의 DB 볼륨을 연결하지 않습니다.

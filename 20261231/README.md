# Day 09 · LangGraph 실습

**12월 31일 | 5교시 | 실습 115분**

28일치 전력 사용량으로 다음 날 사용량을 예측하는 요청을 다룹니다. 하루가 빠지면 예측을 건너뛰고, 전력 서버가 잠시 응답하지 않으면 한 번 더 요청합니다. 1교시에는 문장 하나를 돌려주는 그래프로 시작해서 5교시에 이 두 가지 판단을 직접 연결합니다.

## 시작하기

압축을 푼 폴더에서 Git Bash를 엽니다. 수업 환경은 Python 3.13입니다. 이미 `Day09/mentee`에 있다면 첫 줄은 건너뜁니다.

~~~bash
cd Day09/mentee
python --version
python -c "import sys; print(sys.executable)"
python -m pip install -r requirements.txt
python -m pip check
~~~

패키지 설치 후에는 기본 실습을 모두 로컬에서 실행할 수 있습니다. GPU, API 키, 별도 서버는 필요 없습니다.

**난이도 한 개만 선택합니다.** 아래 표에서 해당하는 `cd` 명령을 한 번 실행하세요. 이후 5교시가 끝날 때까지 `check.py`가 있는 이 폴더에서 작업합니다.

| 과정 | 이동 명령 | 작성할 코드 | 문항 |
|---|---|---|---|
| [Basic](01_Basic/README.md) | `cd 01_Basic` | 상태 갱신, 간선 연결, 분기 조건 | 교시당 2개 · 총 10개 |
| [Intermediate](02_Intermediate/README.md) | `cd 02_Intermediate` | 입력 검사, 경로별 처리, 도구 연결 | 교시당 4개 · 총 20개 |
| [Advanced](03_Advanced/README.md) | `cd 03_Advanced` | 분류 결과 검증, 오류 처리, 모듈별 그래프 조립 | 교시당 6개 · 총 30개 |

### 문항 찾기와 검사

1. `python check.py --lesson 1 --scan`을 실행하면 1교시의 미완성 번호와 파일명이 나옵니다. 교시가 바뀌면 숫자만 바꿉니다.
2. VS Code에서 출력된 번호를 검색합니다. 예를 들어 `20261231-B-02-01`은 Basic 2교시 1번입니다.
3. `# TODO`의 요구사항을 읽고, 같은 번호의 `# BEGIN`과 `# END` 사이에서 `raise NotImplementedError(...)` 한 줄을 작성한 코드로 바꿉니다. 두 경계 주석은 남겨 둡니다.
4. 저장한 뒤 아래의 **실행 명령**으로 출력을 보고 **교시 검사**로 채점합니다. `--scan`은 미완성 문항만 찾습니다. 코드가 맞는지는 `--scan`을 빼고 검사합니다.

처음의 `[미완성]`과 종료 코드 1은 아직 작성하지 않은 문항이 있다는 뜻입니다. 교시별 파일은 독립적이라 앞 교시가 덜 끝났어도 현재 교시만 실행할 수 있습니다.

## 1교시 · State와 Node

강의 5~16쪽 · 실습 16쪽 · 20분

**목표**　원문을 담은 `query`와 답을 담은 `answer`를 구분하고, 노드가 돌려준 값이 전체 상태에 어떻게 반영되는지 확인합니다.

먼저 완성된 `01_hello_graph.py`를 실행합니다. `QUERY`를 자기 이름으로 바꾼 뒤 입력과 출력에서 바뀐 필드를 찾아보세요. 두 번째 파일 `01_node_state.py`는 TODO를 작성한 뒤 실행합니다.

| 과정 | 첫 그래프 실행 | 상태 갱신 실습 |
|---|---|---|
| Basic · Intermediate | `python 01_hello_graph.py` | `python 01_node_state.py` |
| Advanced | `python labs/01_hello_graph.py` | `python labs/01_node_state.py` |

**확인**　첫 그래프에서 입력의 `answer`는 빈 문자열입니다. 실행 후 `query`에는 원문이 남고 `answer`에도 같은 문장이 들어갑니다. 두 번째 파일에서는 함수의 반환값과 병합 후의 상태를 비교합니다.

**교시 검사**　`python check.py --lesson 1`

## 2교시 · Edge와 Reducer

강의 17~27쪽 · 실습 27쪽 · 20분

**목표**　`add_node`로 함수를 등록하고 `add_edge`로 실행 순서를 정합니다. 두 노드가 같은 필드를 갱신할 때 값이 교체되는 경우와 누적되는 경우를 비교합니다.

`02_sequence_graph.py`에서 `normalize`가 만든 `clean`을 다음 노드가 읽을 수 있게 연결합니다. `02_reducer_graph.py`는 완성된 비교 예제입니다.

| 과정 | 순차 실행 | 기록 비교 |
|---|---|---|
| Basic · Intermediate | `python 02_sequence_graph.py` | `python 02_reducer_graph.py` |
| Advanced | `python labs/02_sequence_graph.py` | `python labs/02_reducer_graph.py` |

**확인**　`respond`는 노드 이름이고 실행할 함수는 `answer`입니다. A와 B가 각자 자기 이름만 반환해도 기본 교체 방식에서는 `["B"]`만 남습니다. `add`로 누적한 결과는 `["A", "B"]`입니다.

**교시 검사**　`python check.py --lesson 2`

## 3교시 · 조건에 따라 업무 선택하기

강의 28~37쪽 · 실습 37쪽 · 20분

**목표**　요청을 분류해 `task`에 저장하는 함수와, 저장된 값을 읽어 다음 경로를 고르는 함수를 구분합니다. 조건부 간선으로 한 요청이 한 경로만 타도록 연결합니다.

| 과정 | 실행 명령 |
|---|---|
| Basic · Intermediate | `python 03_route_graph.py` |
| Advanced | `python labs/03_route_graph.py` |

**확인**　‘전력 예측’은 `power`로 갑니다. ‘보고서 조회와 전력 예측’처럼 업무가 둘이면 `unsupported`로 분류하고 두 업무를 모두 건너뜁니다. ‘기능 안내’의 방문 기록은 과정마다 다릅니다.

- Basic에서는 `classify`에서 안내 문장까지 만들어 `["classify"]`만 남습니다.
- Intermediate와 Advanced에서는 안내 노드까지 거쳐 `["classify", "help"]`가 남습니다.

**교시 검사**　`python check.py --lesson 3`

## 4교시 · 재시도와 종료 조건

강의 38~47쪽 · 실습 47쪽 · 25분

**목표**　업무 종류, 직전 호출의 상태, 지금까지의 시도 횟수를 함께 보고 재시도 여부를 정합니다. `MAX_ATTEMPTS = 2`에는 첫 호출이 포함됩니다.

| 과정 | 실행 명령 |
|---|---|
| Basic · Intermediate | `python 04_loop_graph.py` |
| Advanced | `python labs/04_loop_graph.py` |

**확인**　아래 세 경우에서 실제로 읽은 결과까지만 표시해 보세요. 세 번째 값이 준비돼 있어도 시도 횟수가 2에 도달하면 더 읽지 않습니다.

| 업무 | 준비된 결과 순서 | 시도 | 최종 판정 |
|---|---|---:|---|
| 전력 | 일시 오류 → 성공 | 2회 | 성공 |
| 전력 | 일시 오류 → 일시 오류 → 성공 | 2회 | 실패 |
| 보고서 | 일시 오류 → 성공 | 1회 | 실패 |

**교시 검사**　`python check.py --lesson 4`

## 5교시 · Tool과 통합 그래프

강의 48~59쪽 · 실습 59쪽 · 30분

**목표**　도구를 직접 호출한 값과 노드를 통해 받은 값을 비교합니다. 이어서 입력 검사, 업무 선택, 결과 확인, 재시도, 최종 답변을 한 그래프에 연결합니다.

### ① 예측 도구 연결

| 과정 | 실행 명령 |
|---|---|
| Basic · Intermediate | `python 05_tool_graph.py` |
| Advanced | `python labs/05_tool_graph.py` |

**확인**　직접 호출한 예측값과 그래프의 `result`에서 날짜·값·단위·모델명이 일치해야 합니다. 기본 실습에서 `fixture`는 경로를 비교하기 위한 고정 응답입니다.

### ② 통합 그래프 실행

Basic과 Intermediate는 `05_graph09.py`를 작성합니다. Advanced는 `graph09/validators.py`, `graph09/router.py`, `graph09/graph.py`의 TODO를 채우고 `graph09/main.py`로 실행합니다.

**Basic · Intermediate**

~~~bash
python 05_graph09.py --case power
python 05_graph09.py --case invalid
python 05_graph09.py --case retry
python 05_graph09.py --case limit
~~~

**Advanced**　`03_Advanced`에서 그대로 실행합니다.

~~~bash
python graph09/main.py --case power
python graph09/main.py --case invalid
python graph09/main.py --case retry
python graph09/main.py --case limit
~~~

### ③ 결과 판독

`trace`는 방문한 노드의 순서, `attempts`는 업무를 호출한 횟수입니다. `retry`와 `limit`는 방문 순서가 같으므로 `status`와 `answer`까지 읽어야 합니다.

| 사례 | 상태 | 시도 | 방문 순서 |
|---|---|---:|---|
| `power` · 정상 28일 | ok | 1회 | prepare → power → verify → finalize |
| `invalid` · 입력 27일 | failed | 0회 | prepare → unsupported → verify → finalize |
| `retry` · 첫 호출만 실패 | ok | 2회 | prepare → power → verify → power → verify → finalize |
| `limit` · 두 번 모두 실패 | failed | 2회 | prepare → power → verify → power → verify → finalize |

`--case` 뒤에 `help`, `unsupported`, `report`, `report-fail`도 지정할 수 있습니다. 실행 기록은 Basic·Intermediate의 `outputs/`, Advanced의 `graph09/outputs/`에 저장됩니다. 예를 들어 `retry`의 기록 파일은 `mock_retry.json`입니다.

**교시 검사**　`python check.py --lesson 5`

## 마무리

~~~bash
python check.py --all
~~~

1~5교시에 모두 `[통과]`가 표시되고 5교시 통합 테스트 결과에 `37 passed`가 나오면 기본 실습은 끝입니다.

| 실행 중 보이는 메시지 | 확인할 곳 |
|---|---|
| `can't open file` | `pwd`와 `ls`로 현재 위치에 `check.py`가 있는지 확인합니다. Advanced는 `labs`나 `graph09` 안으로 이동하지 않습니다. |
| `ModuleNotFoundError` | `python -m pip --version`의 경로와 VS Code에서 선택한 Python 환경을 대조합니다. |
| `NotImplementedError` | 메시지 끝의 문항 번호를 검색합니다. 해당 구간에 남은 `raise` 줄을 구현 코드로 교체합니다. |
| 두 예측의 날짜가 다름 | Tool 예제의 입력은 2014년 12월 31일에 끝나고, `--case power`의 입력은 2020년 1월 28일에 끝납니다. 각각 다음 날을 예측합니다. |

[시작 안내](00_시작하기.html) · [핵심 요약](01_핵심요약.html) · [선택 실습으로 전력 서버 연결하기](실제연동.md)

보고서 작성은 선택 사항입니다. 난이도 폴더의 `reports/`에 설계서와 테스트 결과서 양식이 있습니다. 실제 보고서 Agent는 서버 사용 권한과 호출 예산을 확인한 환경에서만 연결합니다.

---

Day 09 · LangGraph 실습 v8

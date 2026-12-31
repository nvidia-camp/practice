# LangGraph · Advanced 실습

[실습 안내와 시뮬레이터](00_실습안내.html) · [환경 설정](../00_시작하기.html) · [실제 서버 연결](../실제연동.md)

## 첫 실행

Git Bash 또는 PowerShell에서 `check.py`가 있는 `03_Advanced` 폴더를 엽니다. `labs`와 `graph09` 안으로 이동할 필요가 없습니다.

5교시에는 `labs/05_tool_graph.py`를 먼저 엽니다. 통합 그래프의 문항은 `graph09/validators.py`, `graph09/router.py`, `graph09/graph.py`에 있고 실행 파일은 `graph09/main.py`입니다.

~~~sh
python labs/01_hello_graph.py
python check.py --lesson 1 --scan
~~~

VS Code에서 `Ctrl+Shift+F`로 `# TODO 20261231-A-01-01`을 검색해 첫 문항을 엽니다. 각 문항의 `# BEGIN`과 `# END`를 그대로 두고 그 사이의 `raise NotImplementedError(...)`를 구현 코드로 바꿉니다.

처음에 `[미완성]`과 문항 번호가 표시되면 해당 파일을 엽니다. `--scan`은 작성 위치만 검사합니다. 코드를 실행해 결과를 확인하려면 `--scan`을 뺍니다.

## 교시별 실행과 검사

각 교시는 따로 실행할 수 있습니다. 1교시 첫 그래프와 2교시 Reducer 예제는 바로 실행할 수 있는 완성본입니다.

| 주제 | 교안 · 실습 시간 | 문항 | 실행 순서 | 교시 검사 |
|---|---|---:|---|---|
| 1교시 · 첫 그래프와 상태 갱신 | 16쪽 · 20분 | 6 | `python labs/01_hello_graph.py`<br>`python labs/01_node_state.py` | `python check.py --lesson 1` |
| 2교시 · 실행 순서와 기록 | 27쪽 · 20분 | 6 | `python labs/02_sequence_graph.py`<br>`python labs/02_reducer_graph.py` | `python check.py --lesson 2` |
| 3교시 · 업무 선택 | 37쪽 · 20분 | 6 | `python labs/03_route_graph.py` | `python check.py --lesson 3` |
| 4교시 · 재시도와 종료 | 47쪽 · 25분 | 6 | `python labs/04_loop_graph.py` | `python check.py --lesson 4` |
| 5교시 · 도구 호출과 통합 | 59쪽 · 30분 | 6 | `python labs/05_tool_graph.py`<br>`python graph09/main.py` | `python check.py --lesson 5` |

## 결과에서 확인할 점

1. **첫 그래프와 상태 갱신**　업무 이름, 질문의 자료형, 공백 여부를 검사합니다. 요청을 거절했을 때 원문과 오류 사유가 함께 남는지 확인합니다.
2. **실행 순서와 기록**　수동으로 합친 상태와 그래프 결과를 비교합니다. 실제 간선의 양 끝점과 실행 기록에 중복이 생기는 경우도 확인합니다.
3. **업무 선택**　분류기가 제안한 업무의 형식과 요청 의도를 각각 검사합니다. 지원하지 않는 값과 의도가 다른 값을 구별합니다.
4. **재시도와 종료**　응답 코드와 내용에 따라 재시도 여부를 정합니다. 호출 상한에 도달한 경우와 그래프 단계 제한에 걸린 경우를 구별합니다.
5. **도구 호출과 통합**　전력·보고서 응답을 검사하고 입력이 잘못됐을 때 호출을 막습니다. 재시도 경로가 앞서 정의한 규칙과 일치하는지 테스트합니다.

## 5교시 모의 실행

강의의 `app/agent.py`에 해당하는 실습 실행 파일은 `graph09/main.py`입니다. 5교시 문항을 마친 뒤 사례별로 실행해 보세요.

~~~sh
python graph09/main.py --case power
python graph09/main.py --case invalid
python graph09/main.py --case retry
python graph09/main.py --case limit
~~~

나머지 경로는 `--case` 뒤에 아래 표의 값을 넣으면 됩니다.

| `--case` | `status` | `attempts` | 확인할 차이 |
|---|---|---:|---|
| `power` | `ok` | 1 | 28일치로 다음 날 예측 |
| `invalid` | `failed` | 0 | 27일치라서 예측 전에 종료 |
| `retry` | `ok` | 2 | 첫 오류 뒤 두 번째 호출 성공 |
| `limit` | `failed` | 2 | 두 번째 오류 뒤 종료 |
| `help` | `ok` | 0 | 도구 없이 기능 안내 |
| `unsupported` | `failed` | 0 | 미지원 업무 거절 |
| `report` | `ok` | 1 | 보고서 조회 완료 |
| `report-fail` | `failed` | 1 | 보고서 조회 실패 후 종료 |

`retry`와 `limit`는 방문 순서가 같습니다. [graph09/outputs/](graph09/outputs/README.md)의 `mock_retry.json`과 `mock_limit.json`을 열어 `status`, `error`, `calls.power`를 비교하세요.

## 전체 검사

~~~sh
python check.py --all
python -m pytest -q
python -m pytest -q -k tc08
~~~

- `--all`은 1~5교시 예제와 5교시 통합 테스트 37건을 검사합니다. `assert`를 사용하므로 Python의 `-O` 옵션은 뺍니다.
- 통합 테스트만 다시 실행할 때는 두 번째 명령을, 잘못된 전력 응답 6건만 볼 때는 세 번째 명령을 씁니다.
- `failed`는 요청 처리 결과입니다. 테스트는 예상한 실패 사유와 호출 횟수가 맞으면 통과합니다.

**선택 과제 양식**　[Workflow 설계서](reports/01_Workflow_설계서.md) · [테스트 결과서](reports/02_테스트_결과서.md)

---

Day 09 · LangGraph 실습 v8

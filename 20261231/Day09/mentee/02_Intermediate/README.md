# LangGraph · Intermediate 실습

[실습 안내와 시뮬레이터](00_실습안내.html) · [환경 설정](../00_시작하기.html) · [실제 서버 연결](../실제연동.md)

## 첫 실행

Git Bash 또는 PowerShell에서 `check.py`가 있는 `02_Intermediate` 폴더를 엽니다.

~~~sh
python 01_hello_graph.py
python check.py --lesson 1 --scan
~~~

VS Code에서 `Ctrl+Shift+F`로 `# TODO 20261231-I-01-01`을 검색해 첫 문항을 엽니다. 각 문항의 `# BEGIN`과 `# END`를 그대로 두고 그 사이의 `raise NotImplementedError(...)`를 구현 코드로 바꿉니다.

처음에 `[미완성]`과 문항 번호가 표시되면 해당 파일을 엽니다. `--scan`은 작성 위치만 검사합니다. 코드를 실행해 결과를 확인하려면 `--scan`을 뺍니다.

## 교시별 실행과 검사

각 교시는 따로 실행할 수 있습니다. 1교시 첫 그래프와 2교시 Reducer 예제는 바로 실행할 수 있는 완성본입니다.

| 주제 | 교안 · 실습 시간 | 문항 | 실행 순서 | 교시 검사 |
|---|---|---:|---|---|
| 1교시 · 첫 그래프와 상태 갱신 | 16쪽 · 20분 | 4 | `python 01_hello_graph.py`<br>`python 01_node_state.py` | `python check.py --lesson 1` |
| 2교시 · 실행 순서와 기록 | 27쪽 · 20분 | 4 | `python 02_sequence_graph.py`<br>`python 02_reducer_graph.py` | `python check.py --lesson 2` |
| 3교시 · 업무 선택 | 37쪽 · 20분 | 4 | `python 03_route_graph.py` | `python check.py --lesson 3` |
| 4교시 · 재시도와 종료 | 47쪽 · 25분 | 4 | `python 04_loop_graph.py` | `python check.py --lesson 4` |
| 5교시 · 도구 호출과 통합 | 59쪽 · 30분 | 4 | `python 05_tool_graph.py`<br>`python 05_graph09.py` | `python check.py --lesson 5` |

## 결과에서 확인할 점

1. **첫 그래프와 상태 갱신**　원문과 양끝 공백을 지운 문장을 각각 보관합니다. 문장 중간의 공백은 어떻게 될까요?
2. **실행 순서와 기록**　검사, 공백 정리, 답변 작성을 순서대로 연결합니다. 빈 요청과 정상 요청을 연달아 보냈을 때 처음 발생한 오류가 남는지도 확인합니다.
3. **업무 선택**　분류 결과를 네 경로 중 하나에 연결합니다. ‘기능 안내’와 ‘오늘 날씨’가 각각 어떤 노드를 거쳤는지 비교합니다.
4. **재시도와 종료**　시도 횟수에 맞는 모의 응답을 읽고 다음 경로를 정합니다. 두 번째 응답이 준비되지 않은 경우도 처리합니다.
5. **도구 호출과 통합**　전력 도구에는 날짜별 사용량을, 보고서 함수에는 질문을 전달합니다. 호출 횟수와 방문 순서를 대조해 재시도 범위를 확인합니다.

## 5교시 모의 실행

강의의 `app/agent.py`에 해당하는 실습 실행 파일은 `05_graph09.py`입니다. 5교시 문항을 마친 뒤 사례별로 실행해 보세요.

~~~sh
python 05_graph09.py --case power
python 05_graph09.py --case invalid
python 05_graph09.py --case retry
python 05_graph09.py --case limit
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

`retry`와 `limit`는 방문 순서가 같습니다. [outputs/](outputs/README.md)의 `mock_retry.json`과 `mock_limit.json`을 열어 `status`, `error`, `calls.power`를 비교하세요.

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

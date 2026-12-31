# day09_demo · FastAPI로 실행하는 LangGraph Agent

`POST /graph/ask`에 업무와 입력을 보내면 처리 상태, 답변, 호출 횟수, 방문한 노드가 돌아옵니다. 기본 모드는 `mock`입니다. 서버 연결이나 API 키 없이 그래프부터 실행할 수 있습니다.

## 1. 그래프만 실행

아래 명령의 시작 위치는 압축을 푼 폴더입니다. 이미 `day09_demo` 안에 있으면 첫 줄을 건너뜁니다. 이후 명령은 모두 `day09_demo`에서 실행합니다.

~~~bash
cd day09_demo
python -m pip install -r requirements.txt
python -m pip check
python -m app.agent
~~~

~~~text
2020-01-29 예측: 1234.0 GWh (fixture) ['prepare', 'power', 'verify', 'finalize']
~~~

`app.agent`는 2020년 1월 1~28일의 예시 데이터를 만들어 `fake_power`로 보냅니다. `fixture`는 고정값입니다. `DEMO_MODE` 설정과 관계없이 이 명령은 전력 서버에 접속하지 않습니다.

## 2. API에서 같은 그래프 실행

~~~bash
python -m app.main
~~~

[실행 모드](http://127.0.0.1:8020/health)가 `mock`인지 확인합니다. [API 문서](http://127.0.0.1:8020/docs)에서 **POST /graph/ask → Try it out**을 누르고 본문을 아래 내용으로 바꾼 뒤 **Execute**를 누릅니다.

~~~json
{"task":"help"}
~~~

~~~json
{
  "status": "ok",
  "answer": "지원 기능은 보고서 조회와 28일 전력 기반 다음 날 예측입니다.",
  "attempts": 0,
  "trace": ["prepare", "help", "verify", "finalize"]
}
~~~

기능 안내에는 업무 도구가 필요 없어 `attempts`가 0입니다. 네 개의 노드를 거쳤다는 사실은 `trace`에서 확인할 수 있습니다.

| 요청 본문 | HTTP | 결과 |
|---|---:|---|
| `{"task":"report","query":"보고서 조회 요청"}` | 200 | `report`가 모의 응답을 한 번 받아 반환 |
| [data/power_request.json](data/power_request.json) 전체 | 200 | `ok`, 1회. 마지막 입력일이 2014-12-31이므로 예측 대상은 2015-01-01 |
| 같은 본문에서 마지막 하루를 뺀 27일치 | 200 | `failed`, 0회. `prepare`가 `unsupported`로 전환 |
| `{"task":"help","trace":[]}` | 422 | 요청 형식 오류. 서버가 관리하는 필드를 보냈으므로 그래프 실행 전 거절 |
| `{"task":"weather"}` | 422 | `AskRequest`가 허용하는 업무는 `report`, `power`, `help` 세 가지 |

브라우저 없이도 요청할 수 있습니다. 서버를 켜 두고 별도의 Git Bash에서 `day09_demo`로 이동합니다.

~~~bash
curl -sS -X POST http://127.0.0.1:8020/graph/ask -H 'Content-Type: application/json' -d '{"task":"help"}'
curl -sS -X POST http://127.0.0.1:8020/graph/ask -H 'Content-Type: application/json' --data-binary @data/power_request.json
~~~

## 3. 요청이 지나는 코드

11월 27일 프로젝트에서 `create_agent`에 도구를 등록하던 위치가 [app/agent.py](app/agent.py)입니다. 이번에는 `build_graph`에 노드를 등록하고 직접 간선을 연결합니다.

| 순서 | 파일 | 동작 |
|---|---|---|
| 준비 | [app/main.py](app/main.py), [settings.py](app/core/settings.py), [runtime.py](app/core/runtime.py) | 첫 요청에 Runtime을 만들고 사용할 함수를 연결합니다. 이후 요청은 컴파일된 그래프를 재사용합니다. |
| 1 | [app/schemas/agent.py](app/schemas/agent.py), [app/api/agent.py](app/api/agent.py) | FastAPI가 `AskRequest`를 검증한 뒤 `runtime.agent.ask(body)`를 호출합니다. |
| 2 | [app/agent.py](app/agent.py) | `AgentService.ask`는 새 `trace`로 시작합니다. `prepare`가 입력을 확인하고 `route`가 `task`에 따라 한 경로를 선택합니다. |
| 3 | [power_tool.py](app/tools/power_tool.py), [report_tool.py](app/tools/report_tool.py) | 전력 요청은 날짜별 사용량을, 보고서 요청은 질문을 전달합니다. `help`와 `unsupported`는 도구를 건너뜁니다. |
| 4 | [validator.py](app/services/validator.py), [errors.py](app/services/errors.py) | 업무 노드에서 응답 형식을 검사하고 오류가 일시적인지 구분합니다. |
| 5 | [app/agent.py](app/agent.py) | `verify`에 경로가 모이면 `after_verify`가 재시도 여부를 정합니다. `finalize`가 만든 답변을 `AskResponse`로 돌려줍니다. |

## 4. 교시별 예제

| 교시 · 강의 쪽 | 실행 명령 | 출력에서 확인할 부분 |
|---|---|---|
| 1 · 11쪽 | `python -m scripts.hello_graph` | 원문과 같은 `answer` |
| 1 · 14~15쪽 | `python -m scripts.node_state` | `normalize`가 반환한 `clean`과 원래의 `query` |
| 2 · 23쪽 | `python -m scripts.sequence_graph` | `respond`로 등록한 `answer` 함수의 결과 |
| 2 · 25~26쪽 | `python -m scripts.reducer_graph` | 노드별 변경값과 누적된 `["A", "B"]` |
| 3 · 34쪽 | `python -m scripts.route_graph` | ‘기능 안내’는 `classify → help`. Basic에서는 `classify`에서 바로 종료 |
| 4 · 45~46쪽 | `python -m scripts.loop_graph` | 첫 일시 오류 뒤 전력 2회, 보고서 1회 |
| 5 · 50쪽 | `python -m scripts.add_tool` | 정수 인자 `a`, `b`와 3 + 5의 결과 8 |
| 5 · 54~57쪽 | `python -m app.agent` | `prepare → power → verify → finalize` |

3교시 예제는 질문의 단어로 업무를 분류합니다. 5교시 API에서는 요청 본문의 `task`가 업무를 지정합니다.

## 5. 테스트

~~~bash
python -m pytest -q tests/test_day09_demo.py
python -m pytest -q
~~~

첫 명령은 그래프 6건을 검사합니다. 두 번째 명령은 이 6건에 API 및 설정 관련 8건을 더해 총 14건입니다. [Day09](../Day09/mentee/README.md)의 37건은 각 난이도 폴더에서 `python check.py --lesson 5`로 실행합니다.

## 6. 실제 전력 모델 연결 · 선택

[power_lab](../Day09/mentor/power_lab/README.md)을 별도 터미널에서 먼저 실행합니다. 동봉 서버의 기본 포트는 8011, 기존 Day08 서버는 8010입니다. 둘 중 하나만 사용합니다.

기존 시연 API가 실행 중이면 Ctrl+C로 종료합니다. `day09_demo`에서 처음 한 번 `cp -n .env.example .env`로 설정 파일을 복사합니다. 동봉 서버를 쓴다면 `.env`에서 아래 두 줄을 맞춥니다.

~~~dotenv
POWER_BASE_URL=http://127.0.0.1:8011
DEMO_MODE=live
~~~

~~~bash
python -m scripts.live_power
python -m app.main
~~~

첫 명령은 `DEMO_MODE`와 무관하게 실제 모델에 [28일치 입력](data/power_request.json)을 보냅니다. 두 번째 명령으로 API를 띄운 뒤 같은 JSON을 `POST /graph/ask`로 보내 날짜, 모델, 값, 단위를 비교합니다.

- `/health`는 시연 API의 설정을 보여 줍니다. 전력 모델의 준비 상태는 `/ai-core/health`에서 별도로 확인합니다.
- 설정 우선순위는 터미널 환경 변수, `.env`, 기본값 순입니다. 포트는 `DEMO_PORT`에서 바꿀 수 있습니다. 설정을 바꾸면 서버를 재시작합니다.
- 보고서 연동은 별도입니다. 사용 권한과 호출 예산이 있는 서버에서만 `REPORT_BASE_URL`과 `ALLOW_REPORT_LIVE=1`을 설정합니다. 인증이 필요하면 `REPORT_LAB_TOKEN`과 `REPORT_CA_FILE`도 지정합니다. 보고서 요청은 자동으로 재시도하지 않습니다.
- 종료할 때 각 서버에서 Ctrl+C를 누릅니다. 다음 모의 실행에 앞서 `DEMO_MODE=mock`, `ALLOW_REPORT_LIVE=0`을 확인합니다.

---

Day 09 · LangGraph 실습 v8

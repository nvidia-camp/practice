# 7교시 · Agent 호출 경로 연결

Advanced　·　강의 65~75쪽　·　5개 단계

한 AI Core를 예측 함수, LangChain Tool, MCP와 HTTP에서 재사용합니다.

## 시작 조건

6교시의 세 응답을 확인하고 아래 7교시 문항을 먼저 완성하세요. 서버는 작성과 저장이 끝난 뒤 시작합니다.

## 75쪽에서 확인할 과제

MCP의 초기화, 목록, 호출, 잘못된 인자 처리를 따라가세요. 기존 앱에서는 원래 쓰던 조회 경로와 새 /ai-core/health를 모두 재검사합니다.

## 시연과 코드 해설

### 20261230-A-07-01　예측 전용 호출부 교체하기 [필수]

`model_slot.py` · 배포본 43행 부근에서 `20261230-A-07-01` 검색

provider에는 고정 응답을 주는 ChatForecast 또는 실제 AI Core가 전달됩니다. req로 공통 invoke를 호출하세요. 반환 사전을 Pydantic의 Answer로 검증해 객체 answer에 담으세요. 모델명을 직접 적지 마세요.

~~~python
answer = Answer.model_validate(provider.invoke(req))
~~~

예측과 문장 생성을 분리하면 동일한 함수가 여러 예측 공급자를 사용할 수 있습니다. model_validate가 task, date, value, unit을 확인합니다. 날짜가 입력 다음 날인지까지 보장하지는 않으므로 다음 조건문에서 따로 검사합니다.

### 20261230-A-07-02　도구 입력 스키마를 업무별로 정리하기 [필수]

`mcp_stdio.py` · 배포본 30행 부근에서 `20261230-A-07-02` 검색

schema는 요청 모델에서 생성한 JSON Schema입니다. 도구 이름으로 결정되는 task를 properties와 required 두 곳에서 제거하세요. 목록 조회 시 표는 values, 사진은 image_b64, 전력은 days만 필수로 남아야 합니다.

~~~python
schema["properties"].pop("task")
schema["required"].remove("task")
~~~

서버가 업무 구분자를 채웁니다. properties만 지우고 required에 남기면 호출자가 채울 수 없는 필드를 요구하게 됩니다.

### 20261230-A-07-03　MCP 요청을 AI Core로 연결하기 [필수]

`mcp_stdio.py` · 배포본 46행 부근에서 `20261230-A-07-03` 검색

도구 이름에 맞는 요청 클래스 cls와 업무명 task가 이미 정해졌습니다. params에서 arguments 사전을 꺼내 요청 객체 req를 생성하세요. 공통 추론기로 실행해 result에 저장합니다. 잘못된 날짜는 아래 예외 처리로 전달하세요.

~~~python
req = cls(task=task, **params.get("arguments", {}))
result = core.invoke(req)
~~~

클라이언트가 보낸 인자를 해당 업무의 Pydantic 모델에 넣어 검증합니다. FastAPI와 같은 Core를 써야 전처리 규칙이 갈라지지 않습니다.

### 20261230-A-07-04　초기화 완료 알림 보내기 [필수]

`mcp_client.py` · 배포본 57행 부근에서 `20261230-A-07-04` 검색

initialize 응답 검증이 끝났습니다. notifications/initialized에 빈 매개변수 사전을 실어 self.send로 보내세요. 알림 모드를 켜서 ID를 붙이지 않고 응답을 기다리지 않게 하세요. 다음 tools/list가 성공해야 합니다.

~~~python
self.send("notifications/initialized",{},notice=True)
~~~

초기화 요청은 응답을 기다리지만 완료 알림은 기다리지 않습니다. 이 서버는 완료 알림을 확인한 뒤 도구 호출을 받습니다.

### 20261230-A-07-05　선택한 MCP 도구 호출하기 [필수]

`mcp_client.py` · 배포본 72행 부근에서 `20261230-A-07-05` 검색

name과 args가 준비되었습니다. tools/call 요청의 매개변수에 name과 arguments를 채워 self.send에 전달하세요. 결과 객체를 result에 담습니다. 아래에서 isError를 확인한 뒤 content의 텍스트를 읽습니다.

~~~python
result = self.send("tools/call", {"name":name,"arguments":args})
~~~

목록의 순서를 믿지 않고 업무에 대응하는 도구 이름을 사용합니다. 요청 ID를 대조하는 단계는 send가 맡고 도구 실행 오류는 여기서 구분합니다.

## 실행 순서

### 1. 서버를 열기 전에 7교시 문항 완성

70쪽은 두 터미널을 사용하는 시연입니다. 수강생은 75쪽의 해당 난이도 문항을 먼저 완성한 뒤 서버를 시작합니다. 같은 난이도 폴더, 가상환경, 모델 설정을 사용하는 Git Bash 터미널 두 개를 엽니다. 서버를 먼저 실행했다면 터미널 A에서 Ctrl+C로 종료하고 수정한 파일을 저장하세요.

~~~bash
python lab.py
python model_slot.py
~~~

1~7교시가 모두 완성됐는지 확인합니다. `model_slot.py`는 고정 응답을 주는 모의 채팅 모델과 실제 전력 모델을 같은 규칙으로 검사합니다. 날짜와 단위를 대조하세요. 유료 LLM 호출은 없습니다.

### 2. 터미널 A · 기존 보고서 앱 실행

~~~bash
python -m uvicorn existing_app:app --host 127.0.0.1 --port 8010
~~~

서버가 시작될 때까지 기다리고 이 터미널은 열어 둡니다. 8010번을 이미 사용 중이면 `--port 8011`로 시작하고, 아래 터미널 B의 `BASE`도 `http://127.0.0.1:8011`로 바꾸세요.

### 3. 터미널 B · 서버와 모델 준비 확인

~~~bash
BASE=http://127.0.0.1:8010
curl -fsS "$BASE/reports/63"
curl -fsS "$BASE/ai-core/health"
curl -fsS "$BASE/ai-core/model-info"
~~~

기존 보고서 63번, 준비 상태 200과 `{"ready":true}`, 세 업무의 모델 이름과 입력 규칙을 순서대로 확인하세요. 서버 시작 메시지만으로 모델 준비를 판단할 수 없습니다. 503이면 A의 오류 메시지, 7교시 미완성 문항, 경로와 가중치를 확인한 뒤 서버를 재시작하세요.

### 4. 터미널 B · 같은 입력으로 네 경로 대조

위에서 `BASE`를 지정한 터미널을 그대로 사용합니다.

~~~bash
python requests_demo.py "$BASE"
python agent_tools.py --http --base "$BASE"
python agent_demo.py --via all --with-http --base "$BASE"
python test_work.py 7
~~~

| 명령 | 확인할 내용 |
|---|---|
| `requests_demo.py` | 표·사진·전력 요청 3건은 HTTP 200, 27일치 전력 요청은 422입니다. `outputs/http.json`에 기록됩니다. |
| `agent_tools.py` | 세 LangChain 도구의 `invoke`가 HTTP로 요청을 전달합니다. Intermediate 7교시 4번의 실행 위치입니다. |
| `agent_demo.py` | 직접 호출, LangChain Tool, MCP, 실제 HTTP의 응답을 비교합니다. `outputs/agent_all.json`의 direct, tool, mcp, http 네 항목을 확인합니다. |
| `test_work.py 7` | 예측 어댑터, 도구 실행, MCP 스키마, 앱 내부 API와 HTTP 요청 인자를 검사합니다. 실제 서버 응답은 앞의 HTTP 명령에서 확인합니다. |

`--via all`만 쓰면 직접 호출·도구·MCP 세 경로만 확인합니다. 실제 서버까지 대조하려면 `--with-http`를 함께 사용합니다. 보고 담당과 검토 담당은 같은 입력으로 결과를 다시 계산합니다. 응답이 같아도 오분류를 재현했을 수 있습니다.

### 5. MCP 메시지 확인과 종료

`mcp_client.py`에서 `Client.start`가 `initialize` 응답의 버전과 기능을 확인합니다. 완료 알림 `notifications/initialized`는 응답을 기다리지 않습니다. `tools/list`로 세 도구의 이름을 확인하고 `Client.invoke`에서 `tools/call`을 보냅니다. `mcp_stdio.py`는 요청을 검증한 뒤 공통 추론 함수를 호출합니다.

클라이언트가 로컬 서버를 자식 프로세스로 시작하므로 별도 MCP 터미널이 필요 없습니다. 서버의 표준 출력에는 응답만 쓰고 설명용 메시지는 표준 오류로 보냅니다. 점검이 끝나면 터미널 A에서 Ctrl+C로 종료하세요.

## 강사 진행 메모


model_slot은 고정된 모의 예측과 실제 모델 출력을 대조합니다. LangChain은 코드가 도구를 고르고 MCP는 stdio 자식 프로세스에서 목록을 조회해 실행합니다. 실제 LLM의 자율적인 도구 선택은 후속 수업입니다.

각 교시의 권장 시간은 도입 5분, 코드 시연 10분, 개별 실습 25분, 검증 및 피드백 10분입니다. 학습이 늦어지면 제공 가중치로 다음 교시를 먼저 시연하고 개인 실행은 이어서 확인합니다.

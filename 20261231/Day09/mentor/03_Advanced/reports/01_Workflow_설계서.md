# 선택 과제 · Workflow 설계서 · Advanced · 작성 예시

2026.12.31 · 5교시 모의 실행

## 1. 입력과 처리 규칙

강의 48~59쪽 · `graph09/graph.py`에서 간선을, `graph09/nodes.py`와 `graph09/router.py`에서 노드와 조건 함수를 찾을 수 있습니다.

| 설계 대상 | 구현과 근거 |
|---|---|
| 업무 범위 | 보고서 조회, 다음 날 전력 예측, 기능 안내 중 하나를 선택한다. |
| 입력과 출력 | `task`와 업무에 따라 `query` 또는 `days`를 받는다. 실행 결과에서 `status`, `answer`, `attempts`, `trace`를 읽는다. |
| 입력 검증 | 질문은 양끝 공백을 뺀 5~1,000자다. 전력 입력은 날짜 순으로 연속된 28일치이며 매일 0보다 크고 100,000 이하인 GWh 값이 필요하다. |
| 상태 갱신 | 노드는 바뀐 값만 보낸다. `trace`는 `add`로 새 항목을 이어 붙이고, 나머지 필드는 새 값으로 교체한다. |
| 업무 선택 | `route`가 검사 후의 `task`를 읽는다. 지원하지 않는 업무나 잘못된 입력은 `unsupported`에서 처리해 도구 호출을 막는다. |
| 전력 응답 | `task=power`, 마지막 입력일의 다음 날, `GWh` 단위, 공백을 뺀 뒤에도 남는 모델명이 필요하다. 값은 유한한 정수 또는 실수여야 한다. |
| 보고서 응답 | 답변이 비어 있지 않고 `sources`와 `tool_trace`가 목록이어야 한다. 처리 상태가 `completed`일 때만 성공이다. |
| 종료 조건 | 전력 예측의 첫 시도가 일시 오류일 때만 한 번 더 시도한다. 보고서는 조회가 실패해도 자동으로 다시 호출하지 않는다. |
| 단계 제한 | 통합 실행기는 `invoke`에 `recursion_limit=20`을 지정한다. 전력 호출 상한은 `MAX_ATTEMPTS=2`다. |

## 2. 실행 경로와 상태 변화

각 노드는 이번 방문 이름 하나를 `trace`에 보탠다. 두 조건 함수는 경로만 선택하므로 방문 기록에 남지 않는다.

| 단계 | 직접 읽는 State 필드 | 변경값 또는 선택한 경로 |
|---|---|---|
| `prepare` | `task`, `query`, `days` | 검사한 업무명, 시도 0회, `pending`, 빈 결과와 오류·답변. 유효하지 않으면 `task=unsupported` |
| `route` · 조건 함수 | `task` | `report`, `power`, `help`, `unsupported` 중 하나 |
| `power` | `days`, `attempts` | 시도 횟수 1 증가. 성공하면 결과와 `ok`, 오류가 나면 사유와 `temporary` 또는 `failed` |
| `report` | `query` | 시도 1회. 응답 형식과 처리 상태로 `status`, `result`, `error` 결정 |
| `help` | 없음 | `status=ok` |
| `unsupported` | 없음 | `status=failed`, `error=invalid_or_unsupported` |
| `verify` | 없음 | `trace`에 `verify`만 추가 |
| `after_verify` · 조건 함수 | `task`, `status`, `attempts` | 전력의 일시 오류이고 시도 횟수가 2회 미만이면 `retry → power`, 그 외에는 `finish → finalize` |
| `finalize` | `status`, 성공 시 `task`와 필요한 `result`, 실패 시 `error` | `answer` 작성. 실패하면 `status=failed`로 확정 |

## 3. 요청별 실행 기록

`03_Advanced`에서 `python graph09/main.py --case power`를 실행합니다. 나머지 사례는 `--case` 뒤의 이름만 바꿉니다.

| `--case` | `trace` | `attempts` | 근거 |
|---|---|---:|---|
| `power` | `prepare → power → verify → finalize` | 1 | 연속 28일 입력 정상 처리 |
| `retry` | `prepare → power → verify → power → verify → finalize` | 2 | 첫 일시 오류 뒤 전력만 재시도 |
| `invalid` | `prepare → unsupported → verify → finalize` | 0 | 27일치 입력 거절 |

TC-06에서 같은 그래프에 `help`와 `report`를 차례로 보냈다. 요청마다 빈 `trace`로 시작하므로 두 번째 기록에 `help`가 남지 않았다.

---

Day 09 · LangGraph 실습 v8

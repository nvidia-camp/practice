"""5교시 · Intermediate | 전력 입력, 응답 검사, 조건 분기와 재시도 통합 (교안 48~59쪽 · 2단계)

python 05_graph09.py               모의 호출로 실행 경로 점검
python 05_graph09.py --live-power  준비된 Day08 서버에서 전력 예측
모델 재학습 없이 호출 함수를 바꿔 두 실행 결과의 구조를 비교합니다.
"""
from datetime import date, timedelta
from math import isfinite
from operator import add
from typing import Annotated, Callable, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from adapters.live import CallFailure

MAX_ATTEMPTS = 2  # 최대 2회 시도 = 최초 1회 + 재시도 1회
TASKS = ("report", "power", "help", "unsupported")


class State(TypedDict, total=False):
    # total=False로 두면 아직 처리하지 않은 결과 필드는 초기 입력에서 생략할 수 있습니다.
    task: str
    query: str
    days: list[dict]
    attempts: int
    status: str
    result: dict
    error: str
    answer: str
    # trace만 누적하고 나머지는 새 값으로 교체합니다.
    trace: Annotated[list[str], add]


def finite_number(value) -> bool:
    try:
        # type을 정확히 확인하여 bool을 제외합니다. isfinite는 NaN과 무한대를 거릅니다.
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


def valid_days(days) -> bool:
    if not isinstance(days, list) or len(days) != 28:
        return False
    dates = []
    for row in days:
        if not isinstance(row, dict) or set(row) != {"date", "gwh"}:
            return False
        if not finite_number(row["gwh"]) or not 0 < row["gwh"] <= 100000:
            return False
        try:
            current = date.fromisoformat(row["date"])
        except (TypeError, ValueError):
            return False
        # fromisoformat은 20200101도 읽으므로 다시 변환하여 YYYY-MM-DD만 허용합니다.
        if current.isoformat() != row["date"]:
            return False
        dates.append(current)
    # 예측은 마지막 날의 다음 날을 대상으로 합니다. 날짜 표현의 상한을 미리 검사합니다.
    if dates[-1] == date.max:
        return False
    # (1일, 2일), (2일, 3일)처럼 한 칸씩 밀어 묶으면 순서 오류까지 잡아낼 수 있습니다.
    return all(b - a == timedelta(days=1) for a, b in zip(dates, dates[1:]))


def prepare(state: State) -> dict:
    task = state.get("task", "")
    question = state.get("query", "")
    valid = (
        task == "help"
        or (task == "report" and isinstance(question, str) and 5 <= len(question.strip()) <= 1000)
        or (task == "power" and valid_days(state.get("days")))
    )
    # 잘못된 요청은 업무 Node에 진입하지 않아야 하므로 attempts가 0으로 남습니다.
    return {
        "task": task if valid else "unsupported", "attempts": 0,
        "status": "pending", "result": {}, "error": "", "answer": "", "trace": ["prepare"],
    }


def route(state: State) -> str:
    # 3교시의 키워드 분류와 달리 여기서는 검증이 끝난 명시적 업무 이름을 사용합니다.
    return state["task"]


def valid_power(result, days: list[dict]) -> bool:
    # 입력은 prepare에서 확인했습니다. 출력 숫자를 고정하면 다른 가중치의 정상 응답까지 거부합니다.
    expected = date.fromisoformat(days[-1]["date"]) + timedelta(days=1)
    return (
        isinstance(result, dict)
        and result.get("task") == "power"
        and isinstance(result.get("model"), str)
        and bool(result["model"].strip())
        and result.get("date") == expected.isoformat()
        and result.get("unit") == "GWh"
        and finite_number(result.get("value"))
    )


def after_verify(state: State) -> Literal["retry", "finish"]:
    # 해설 20261231-I-05-03 · 일시적인 전력 오류에서만 한 번 더 시도하기
    # verify를 지날 때마다 직전 시도의 상태를 읽는다. 전력의 첫 일시 오류만 retry이고 형식 오류나 두 번째 실패는 finish다.
    # 기존 보고서 Agent에는 자체 호출 한도가 있다. 바깥 그래프가 다시 요청하면 내부 작업까지 반복될 수 있다.
    # BEGIN 20261231-I-05-03
    if (state["task"] == "power" and state["status"] == "temporary"
            and state["attempts"] < MAX_ATTEMPTS):
        return "retry"
    return "finish"
    # END 20261231-I-05-03


def help_node(state: State) -> dict:
    return {"status": "ok", "trace": ["help"]}


def unsupported(state: State) -> dict:
    return {"status": "failed", "error": "invalid_or_unsupported", "trace": ["unsupported"]}


def verify(state: State) -> dict:
    # 실제 응답 검사는 업무 Node에서 끝났습니다. verify 통과 횟수를 trace에 남깁니다.
    return {"trace": ["verify"]}


def finalize(state: State) -> dict:
    if state["status"] != "ok":
        # temporary 상태로 반복 상한에 걸려도 최종 결과에는 failed로 표시합니다.
        return {"status": "failed", "answer": "처리하지 못했습니다. " + state["error"],
                "trace": ["finalize"]}
    if state["task"] == "power":
        r = state["result"]
        answer = f'{r["date"]} 예측: {r["value"]} {r["unit"]} ({r["model"]})'
    elif state["task"] == "report":
        answer = state["result"]["answer"]
    else:
        answer = "지원 기능은 보고서 조회와 28일 전력 기반 다음 날 예측입니다."
    return {"answer": answer, "trace": ["finalize"]}


def build_graph(report_call: Callable, power_call: Callable):
    # 바깥 함수가 받은 호출자를 안쪽 함수가 기억합니다. Graph 조립 중에는 요청을 보내지 않습니다.
    def report(state: State) -> dict:
        try:
            r = report_call(state["query"].strip())
            if not (
                isinstance(r, dict)
                and r.get("status") in ("completed", "insufficient_evidence", "incomplete")
                and isinstance(r.get("answer"), str) and r["answer"].strip()
                and isinstance(r.get("sources"), list) and isinstance(r.get("tool_trace"), list)
            ):
                raise CallFailure("report_contract")
            # HTTP 전송이 성공해도 Agent가 근거를 찾지 못했다면 업무는 미완료입니다.
            completed = r["status"] == "completed"
            return {"attempts": 1, "result": r, "status": "ok" if completed else "failed",
                    "error": "" if completed else r["status"], "trace": ["report"]}
        except CallFailure as exc:
            # 기존 Agent 내부에 별도 호출 한도가 있어 바깥 그래프에서는 재호출하지 않습니다.
            return {"attempts": 1, "status": "failed", "error": exc.code,
                    "result": {}, "trace": ["report"]}

    def power(state: State) -> dict:
        attempts = state["attempts"] + 1
        try:
            r = power_call(state["days"])
            if not valid_power(r, state["days"]):
                raise CallFailure("power_contract")
            # 두 번째 시도에서 성공했다면 이전 오류를 비웁니다.
            return {"attempts": attempts, "result": r, "status": "ok",
                    "error": "", "trace": ["power"]}
        except CallFailure as exc:
            return {"attempts": attempts, "error": exc.code, "result": {}, "trace": ["power"],
                    "status": "temporary" if exc.retryable else "failed"}

    g = StateGraph(State)
    for name, function in [
        ("prepare", prepare), ("report", report), ("power", power), ("help", help_node),
        ("unsupported", unsupported), ("verify", verify), ("finalize", finalize),
    ]:
        g.add_node(name, function)
    g.add_edge(START, "prepare")

    # 해설 20261231-I-05-04 · 업무 선택과 재시도를 조건부 Edge로 묶기
    # 첫 분기에서는 route가 TASKS 중 하나를 고른다. 선택한 업무가 끝나면 verify로 모여 after_verify가 다음 경로를 정한다.
    # retry는 power로 바로 돌아가므로 횟수가 초기화되지 않는다. finish는 finalize로 가서 답변을 한 번만 만든다.
    # BEGIN 20261231-I-05-04
    g.add_conditional_edges("prepare", route, {name: name for name in TASKS})
    for name in TASKS:
        g.add_edge(name, "verify")
    g.add_conditional_edges("verify", after_verify, {"retry": "power", "finish": "finalize"})
    g.add_edge("finalize", END)
    # END 20261231-I-05-04
    return g.compile()


if __name__ == "__main__":
    from adapters.demo import run_demo

    run_demo(build_graph)

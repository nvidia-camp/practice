"""5교시 · Basic | 업무 한 개를 선택하고 응답까지 연결하기 (교안 48~59쪽 · 2단계)

실행  python 05_graph09.py
build_graph()에 경로를 정의하고 valid_power와 valid_report에서 도구의 응답을 검사합니다.
기본 실행은 모의 요청입니다. --case retry로 첫 호출이 실패하는 경우를 재현할 수 있습니다.
"""
from datetime import date, timedelta
from math import isfinite
from operator import add
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from adapters.live import CallFailure

MAX_ATTEMPTS = 2  # 첫 번째 호출을 포함한 횟수


class State(TypedDict, total=False):
    # 처음에는 task와 해당 업무의 입력만 있어도 됩니다.
    task: str
    query: str
    days: list[dict]
    attempts: int
    status: str
    result: dict
    error: str
    answer: str
    # 각 노드가 자기 이름만 보내면 add가 방문 순서대로 이어 붙입니다.
    trace: Annotated[list[str], add]


def prepare(state: State) -> dict:
    """요청을 확인하고, 잘못된 입력은 외부 호출 없이 종료할 경로로 보냅니다."""
    task = state.get("task", "")
    query = state.get("query", "")
    valid = (
        task == "help"
        or (task == "report" and isinstance(query, str) and 5 <= len(query.strip()) <= 1000)
        or (task == "power" and valid_days(state.get("days")))
    )
    # 시도 횟수를 0부터 시작하면 입력 오류와 실제 호출 실패를 구별할 수 있습니다.
    return {
        "task": task if valid else "unsupported", "attempts": 0,
        "status": "pending", "result": {}, "error": "", "answer": "",
        "trace": ["prepare"],
    }


def route(state: State) -> str:
    """3교시에서 분류했던 업무명이 이번에는 입력으로 주어집니다."""
    return state["task"]


def help_node(state: State) -> dict:
    # 도움말은 모델이나 Agent에 요청할 필요가 없으므로 attempts는 그대로 0입니다.
    return {"status": "ok", "trace": ["help"]}


def unsupported(state: State) -> dict:
    return {"status": "failed", "error": "invalid_or_unsupported", "trace": ["unsupported"]}


def verify(state: State) -> dict:
    # 응답 형식은 각 업무 Node가 확인합니다. 여기서는 분기 직전의 위치만 기록합니다.
    return {"trace": ["verify"]}


def after_verify(state: State) -> str:
    """현재 상태를 읽고 다음에 갈 방향만 돌려줍니다."""
    if (state["task"] == "power" and state["status"] == "temporary"
            and state["attempts"] < MAX_ATTEMPTS):
        return "retry"
    return "finish"


def finalize(state: State) -> dict:
    # 재시도 기회를 모두 쓴 temporary도 최종 응답에서는 failed입니다.
    if state["status"] != "ok":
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


def build_graph(report_call, power_call):
    """호출 함수를 인자로 받아 같은 Graph를 모의 환경과 실제 환경에서 사용합니다."""

    def report(state: State) -> dict:
        # 전달받은 report_call을 선택된 경로에서만 실행합니다.
        try:
            r = report_call(state["query"].strip())
            if not valid_report(r):
                raise CallFailure("report_contract")
            completed = r["status"] == "completed"
            return {"attempts": 1, "result": r, "status": "ok" if completed else "failed",
                    "error": "" if completed else r["status"], "trace": ["report"]}
        except CallFailure as exc:
            # 기존 Agent가 내부에서 도구를 여러 번 부를 수 있어 바깥에서는 1회로 제한합니다.
            return {"attempts": 1, "status": "failed", "error": exc.code, "trace": ["report"]}

    def power(state: State) -> dict:
        # 예외가 발생한 요청도 시도한 횟수에 들어가므로 호출 전에 계산합니다.
        attempts = state["attempts"] + 1
        try:
            r = power_call(state["days"])
            if not valid_power(r, state["days"]):
                raise CallFailure("power_contract")
            return {"attempts": attempts, "result": r, "status": "ok",
                    "error": "", "trace": ["power"]}
        except CallFailure as exc:
            return {"attempts": attempts, "error": exc.code, "trace": ["power"],
                    "status": "temporary" if exc.retryable else "failed"}

    # 첫 인수는 노드 이름, 두 번째 인수는 실행할 함수입니다.
    g = StateGraph(State)
    g.add_node("prepare", prepare)
    g.add_node("report", report)
    g.add_node("power", power)
    g.add_node("help", help_node)
    g.add_node("unsupported", unsupported)
    g.add_node("verify", verify)
    g.add_node("finalize", finalize)
    g.add_edge(START, "prepare")

    # 3교시에는 문장에서 업무를 찾았습니다. 여기서는 route가 prepare에서 검사한 task를 읽습니다.
    # 조건부 간선으로 한 요청에서 한 경로만 고릅니다.
    # 네 경로 모두 고정 Edge로 연결하면 원치 않는 업무까지 동시에 실행될 수 있습니다.
    g.add_conditional_edges("prepare", route, {
        "report": "report", "power": "power",
        "help": "help", "unsupported": "unsupported",
    })

    # 해설 20261231-B-05-02 · 선택한 경로를 검증 단계로 연결하고 종료하기
    # 네 경로 중 이번에 실행한 하나만 verify에 도착한다. 각 경로를 따로 연결하므로 나머지 세 경로를 기다리지 않는다.
    # verify 뒤에서 재시도 여부를 가리고, finalize가 답변을 만들면 END에서 실행이 끝난다.
    # BEGIN 20261231-B-05-02
    for name in ("report", "power", "help", "unsupported"):
        g.add_edge(name, "verify")
    g.add_edge("finalize", END)
    # END 20261231-B-05-02

    # retry는 power로, finish는 finalize로 연결됩니다.
    g.add_conditional_edges("verify", after_verify, {"retry": "power", "finish": "finalize"})
    return g.compile()  # 조립한 Graph를 호출할 수 있는 형태로 만듭니다.


# 입력 검사와 응답 검사에 공통으로 쓰는 함수입니다.
def finite_number(value) -> bool:
    # bool은 파이썬에서 int의 하위 타입입니다. True를 전력값 1로 받아들이지 않습니다.
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


def valid_days(days) -> bool:
    """하루 단위로 연속된 28건만 통과시킵니다."""
    if not isinstance(days, list) or len(days) != 28:
        return False
    previous = None
    for row in days:
        if not isinstance(row, dict) or set(row) != {"date", "gwh"}:
            return False
        try:
            current = date.fromisoformat(row["date"])
        except (TypeError, ValueError):
            return False
        if current.isoformat() != row["date"] or current == date.max:
            return False
        if previous is not None and current - previous != timedelta(days=1):
            return False
        if not finite_number(row["gwh"]) or not 0 < row["gwh"] <= 100000:
            return False
        previous = current
    return True


def valid_power(r, days) -> bool:
    # 모델마다 예측값이 달라집니다. 정답 숫자를 고정하지 않고 날짜와 단위 등을 확인합니다.
    tomorrow = date.fromisoformat(days[-1]["date"]) + timedelta(days=1)
    return (isinstance(r, dict) and r.get("task") == "power"
            and isinstance(r.get("model"), str) and bool(r["model"].strip())
            and r.get("date") == tomorrow.isoformat() and r.get("unit") == "GWh"
            and finite_number(r.get("value")))


def valid_report(r) -> bool:
    return (isinstance(r, dict)
            and r.get("status") in ("completed", "insufficient_evidence", "incomplete")
            and isinstance(r.get("answer"), str) and bool(r["answer"].strip())
            and isinstance(r.get("sources"), list) and isinstance(r.get("tool_trace"), list))


if __name__ == "__main__":
    from adapters.demo import run_demo

    run_demo(build_graph)

"""5교시 · Advanced | 업무별 Node. 하나의 Node는 필요한 값을 읽고 바뀐 필드만 돌려줍니다."""
from typing import Callable

from adapters.live import CallFailure
from state import State, new_run
from validators import valid_days, valid_power, valid_report


def prepare(state: State) -> State:
    # 분기 전에 검증을 끝내면 지원하지 않는 요청으로는 외부 함수에 도달하지 않습니다.
    task = state.get("task")
    question = state.get("query")
    if task == "help":
        return new_run("help")
    if task == "report" and isinstance(question, str) and 5 <= len(question.strip()) <= 1000:
        return new_run("report")
    if task == "power" and valid_days(state.get("days")):
        return new_run("power")
    return new_run("unsupported")


def make_report_node(report_call: Callable[[str], dict]):
    """조립할 때 호출 함수를 받아 두고 실제 report 경로에 진입할 때만 사용합니다."""

    def report(state: State) -> State:
        try:
            r = report_call(state["query"].strip())
            if not valid_report(r):
                raise CallFailure("report_contract")
            # 서버가 요청을 수신한 사실과 Agent가 근거를 찾아 업무를 마친 사실을 분리합니다.
            completed = r["status"] == "completed"
            return {
                "attempts": 1, "trace": ["report"], "result": r,
                "status": "ok" if completed else "failed",
                "error": "" if completed else r["status"],
            }
        except CallFailure as exc:
            # 보고서 Agent는 자체 호출 한도를 관리하므로 외부 재시도 대상에서 제외합니다.
            return {"attempts": 1, "trace": ["report"], "result": {},
                    "status": "failed", "error": exc.code}

    # report()처럼 호출하지 않습니다. State는 나중에 Graph가 실행되면서 전달합니다.
    return report


def make_power_node(power_call: Callable[[list[dict]], dict]):
    def power(state: State) -> State:
        # 검증을 통과하지 못한 수치는 응답에 쓰이지 않도록 result를 비웁니다.
        # 업무가 실패해도 1회로 셉니다. 횟수를 올리지 않으면 일시적 오류가 끝없이 반복됩니다.
        attempts = state["attempts"] + 1
        try:
            r = power_call(state["days"])
            if not valid_power(r, state["days"]):
                raise CallFailure("power_contract")
            # 재시도가 성공했을 때 첫 번째 오류 메시지가 남지 않도록 빈 문자열을 명시합니다.
            return {"attempts": attempts, "trace": ["power"], "result": r,
                    "status": "ok", "error": ""}
        except CallFailure as exc:
            return {"attempts": attempts, "trace": ["power"], "result": {},
                    "status": "temporary" if exc.retryable else "failed", "error": exc.code}

    return power


def help_node(state: State) -> State:
    return {"status": "ok", "trace": ["help"]}


def unsupported(state: State) -> State:
    return {"status": "failed", "error": "invalid_or_unsupported", "trace": ["unsupported"]}


def verify(state: State) -> State:
    # 업무별 응답 형식은 위 Node에서 확인했습니다. 여기서는 분기 직전의 위치를 기록합니다.
    return {"trace": ["verify"]}


def finalize(state: State) -> State:
    if state["status"] != "ok":
        # 상한에 걸린 temporary 오류도 최종 사용자에게는 실패로 알립니다.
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

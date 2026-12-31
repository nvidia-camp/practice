"""5교시 54~57쪽 · 전력 예측과 보고서 조회를 한 그래프로 처리한다. 실행은 python -m app.agent."""
from typing import Annotated, TypedDict, Literal, Callable
from operator import add
from langgraph.graph import StateGraph, START, END

from app.schemas.agent import AskRequest, AskResponse
from app.services.errors import CallFailure
from app.services.validator import valid_days, valid_power, valid_report
from app.tools.power_tool import fake_power, sample_days
from app.tools.report_tool import fake_report

MAX_ATTEMPTS = 2  # 최초 요청을 포함한 전력 호출 상한


# 노드가 돌려준 키만 갱신한다. trace에는 add가 새 항목을 이어 붙인다.
class State(TypedDict, total=False):
    task: str
    query: str
    days: list[dict]
    attempts: int
    status: str
    result: dict
    error: str
    answer: str
    trace: Annotated[list[str], add]


# 전력은 연속 28일, 보고서는 앞뒤 공백을 뺀 5~1,000자다. 조건에 맞지 않으면 도구 호출 없이 unsupported로 보낸다.
def prepare(state: State) -> dict:
    task = state.get("task", "")
    query = state.get("query", "")
    ok = (task == "help"
          or (task == "report" and isinstance(query, str)
              and 5 <= len(query.strip()) <= 1000)
          or (task == "power" and valid_days(state.get("days", []))))
    return {"task": task if ok else "unsupported",
            "attempts": 0, "status": "pending", "error": "",
            "result": {}, "answer": "", "trace": ["prepare"]}

def route(state: State) -> Literal["report", "power", "help", "unsupported"]:
    # 조건 함수는 경로 이름만 돌려주므로 trace에 별도 항목이 생기지 않는다.
    return state["task"]


# 호출 함수를 인자로 받아 mock과 live에서 같은 노드와 간선을 쓴다.
def build_graph(report_call: Callable, power_call: Callable):
    def report(state: State) -> dict:
        # 보고서 Agent가 내부 호출 한도를 관리하므로 바깥 그래프는 한 번만 요청한다.
        try:
            r = report_call(state["query"].strip())
            if not valid_report(r):
                raise CallFailure("report_contract")
            status = "ok" if r["status"] == "completed" else "failed"
            return {"attempts": 1, "status": status, "result": r,
                    "error": "" if status == "ok" else r["status"], "trace": ["report"]}
        except CallFailure as e:
            return {"attempts": 1, "status": "failed", "error": e.code,
                    "result": {}, "trace": ["report"]}

    def power(state: State) -> dict:
        attempts = state["attempts"] + 1
        try:
            r = power_call(state["days"])
            if not valid_power(r, state["days"]):
                raise CallFailure("power_contract")
            return {"attempts": attempts, "status": "ok", "error": "",
                    "result": r, "trace": ["power"]}
        except CallFailure as e:
            return {"attempts": attempts, "status": "temporary" if e.retryable else "failed",
                    "result": {}, "error": e.code, "trace": ["power"]}

    def help_node(state: State) -> dict:
        return {"status": "ok", "trace": ["help"]}

    def unsupported(state: State) -> dict:
        return {"status": "failed", "error": "invalid_or_unsupported", "trace": ["unsupported"]}

    def verify(state: State) -> dict:
        # 결과 형식은 각 업무 노드에서 이미 확인했다. 여기서는 네 경로가 합류한 기록만 남긴다.
        return {"trace": ["verify"]}

    def after_verify(state: State) -> Literal["retry", "finish"]:
        # 첫 번째 전력 호출이 일시 오류로 끝난 경우에만 재시도한다.
        if (state["task"] == "power" and state["status"] == "temporary"
                and state["attempts"] < MAX_ATTEMPTS):
            return "retry"
        return "finish"

    def finalize(state: State) -> dict:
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

    g = StateGraph(State)
    for name, fn in [("prepare", prepare), ("report", report), ("power", power),
                     ("help", help_node), ("unsupported", unsupported),
                     ("verify", verify), ("finalize", finalize)]:
        g.add_node(name, fn)
    g.add_edge(START, "prepare")
    g.add_conditional_edges("prepare", route, {
        "report": "report", "power": "power", "help": "help", "unsupported": "unsupported"
    })
    for name in ("report", "power", "help", "unsupported"):
        g.add_edge(name, "verify")
    g.add_conditional_edges("verify", after_verify, {"retry": "power", "finish": "finalize"})
    g.add_edge("finalize", END)
    return g.compile()


class AgentService:
    """서비스 생성 시 컴파일한 그래프를 요청마다 재사용한다."""

    def __init__(self, report_call: Callable, power_call: Callable):
        self.graph = build_graph(report_call, power_call)

    def ask(self, body: AskRequest) -> AskResponse:
        # 요청마다 빈 trace를 넘겨 이전 요청의 방문 기록을 분리한다.
        # recursion_limit은 그래프 단계 수, MAX_ATTEMPTS는 전력 호출 횟수의 상한이다.
        out = self.graph.invoke({**body.model_dump(), "trace": []},
                                config={"recursion_limit": 20})
        return AskResponse(status=out["status"], answer=out["answer"],
                           attempts=out["attempts"], trace=out["trace"])


if __name__ == "__main__":
    # 직접 실행하면 서버 설정과 무관하게 2020년 1월의 모의 입력을 쓴다.
    service = AgentService(fake_report, fake_power)
    result = service.ask(AskRequest(task="power", days=sample_days()))
    print(result.answer, result.trace)

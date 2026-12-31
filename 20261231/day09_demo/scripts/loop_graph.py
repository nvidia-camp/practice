"""4교시 · 첫 호출이 같은 일시 오류로 끝날 때 전력과 보고서의 시도 횟수를 비교한다."""
from typing import Annotated, Literal, TypedDict
from operator import add
from langgraph.graph import StateGraph, START, END

MAX_ATTEMPTS = 2
Outcome = Literal["ok", "temporary", "permanent"]

class State(TypedDict):
    task: Literal["power", "report"]
    outcomes: list[Outcome]  # 재현 가능한 모의 장애
    attempts: int
    status: Literal["pending", "ok", "temporary", "permanent"]
    trace: Annotated[list[str], add]
    answer: str

def execute(state: State) -> dict:
    i = state["attempts"]
    status = state["outcomes"][i] if i < len(state["outcomes"]) else "permanent"
    return {"attempts": i + 1, "status": status, "trace": ["execute"]}

def next_step(state: State) -> Literal["retry", "finish"]:
    if (state["task"] == "power"
            and state["status"] == "temporary"
            and state["attempts"] < MAX_ATTEMPTS):
        return "retry"
    return "finish"

def finish(state: State) -> dict:
    message = "성공" if state["status"] == "ok" else "실패"
    return {"answer": message, "trace": ["finish"]}

builder = StateGraph(State)
builder.add_node("execute", execute)
builder.add_node("finish", finish)
builder.add_edge(START, "execute")
builder.add_conditional_edges("execute", next_step, {
    "retry": "execute", "finish": "finish",
})
builder.add_edge("finish", END)
graph = builder.compile()

if __name__ == "__main__":
    # 첫 호출 전의 상태는 pending이고 attempts는 0이다.
    init: State = {"task": "power", "outcomes": ["temporary", "ok"],
                   "attempts": 0, "status": "pending", "trace": [], "answer": ""}
    for task in ("power", "report"):
        out = graph.invoke({**init, "task": task}, config={"recursion_limit": 12})
        print(task, out["attempts"], out["status"], out["answer"], out["trace"])

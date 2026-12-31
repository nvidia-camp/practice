"""3교시 · 키워드로 업무를 분류하고 선택된 노드 하나만 실행한다."""
from typing import Annotated, Literal, TypedDict
from operator import add
from langgraph.graph import StateGraph, START, END

Task = Literal["report", "power", "help", "unsupported"]

class State(TypedDict):
    query: str
    task: Task
    answer: str
    trace: Annotated[list[str], add]

def classify(state: State) -> dict:
    text = state["query"].strip()
    if "보고서" in text and "전력" in text:
        task = "unsupported"  # 여러 업무가 섞이면 명확화
    elif "보고서" in text:
        task = "report"
    elif "전력" in text:
        task = "power"
    elif "안내" in text or "기능" in text:
        task = "help"
    else:
        task = "unsupported"
    return {"task": task, "trace": ["classify"]}

def choose(state: State) -> Task:
    return state["task"]

def report(state: State) -> dict:
    return {"trace": ["report"], "answer": "보고서 경로 (모의)"}

def power(state: State) -> dict:
    return {"trace": ["power"], "answer": "전력 경로 (모의)"}

def help_node(state: State) -> dict:
    return {"trace": ["help"], "answer": "보고서 또는 전력 기능을 요청하세요."}

def unsupported(state: State) -> dict:
    return {"trace": ["unsupported"], "answer": "지원 업무를 하나씩 명확하게 요청하세요."}

builder = StateGraph(State)
builder.add_node("classify", classify)
builder.add_node("report", report)
builder.add_node("power", power)
builder.add_node("help", help_node)
builder.add_node("unsupported", unsupported)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", choose, {
    "report": "report", "power": "power",
    "help": "help", "unsupported": "unsupported",
})
for name in ("report", "power", "help", "unsupported"):
    builder.add_edge(name, END)
graph = builder.compile()

if __name__ == "__main__":
    for q in ("보고서 조회", "전력 예측", "기능 안내", "보고서 전력", "기타"):
        print(graph.invoke({"query": q, "task": "unsupported", "answer": "", "trace": []}))

"""2교시 · 노드별 변경값과 두 노드가 남긴 최종 trace 비교."""
from typing import Annotated, TypedDict
from operator import add
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    count: int
    trace: Annotated[list[str], add]

def node_a(state: State) -> dict:
    return {"count": state["count"] + 1, "trace": ["A"]}

def node_b(state: State) -> dict:
    return {"count": state["count"] + 1, "trace": ["B"]}

builder = StateGraph(State)
builder.add_node("A", node_a)
builder.add_node("B", node_b)
builder.add_edge(START, "A")
builder.add_edge("A", "B")
builder.add_edge("B", END)
graph = builder.compile()

if __name__ == "__main__":
    print(graph.invoke({"count": 0, "trace": []}))
    for update in graph.stream(
        {"count": 0, "trace": []}, stream_mode="updates"
    ):
        print(update)

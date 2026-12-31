"""2교시 · normalize가 만든 clean을 respond 노드에서 읽는다."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    query: str
    clean: str
    answer: str

def normalize(state: State) -> dict:
    return {"clean": state["query"].strip()}

def answer(state: State) -> dict:
    return {"answer": "접수: " + state["clean"]}

builder = StateGraph(State)
builder.add_node("normalize", normalize)
builder.add_node("respond", answer)
builder.add_edge(START, "normalize")
builder.add_edge("normalize", "respond")
builder.add_edge("respond", END)
graph = builder.compile()

initial = {"query": "  보고서 조회  ", "clean": "", "answer": ""}
if __name__ == "__main__":
    print(graph.invoke(initial))

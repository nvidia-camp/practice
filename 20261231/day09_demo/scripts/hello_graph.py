"""1교시 · START에서 echo를 거쳐 END에 도달하는 최소 그래프."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    query: str
    answer: str

def echo(state: State) -> dict:
    return {"answer": state["query"]}

builder = StateGraph(State)
builder.add_node("echo", echo)
builder.add_edge(START, "echo")
builder.add_edge("echo", END)
graph = builder.compile()

print(graph.invoke({"query": "안녕하세요", "answer": ""}))

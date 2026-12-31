"""1교시 · 원문을 유지한 채 clean과 answer를 차례로 갱신한다."""
from typing import TypedDict

class State(TypedDict):
    query: str
    clean: str
    answer: str

def normalize(state: State) -> dict:
    return {"clean": state["query"].strip()}

def answer(state: State) -> dict:
    return {"answer": "접수: " + state["clean"]}

state = {"query": "  보고서 조회  ", "clean": "", "answer": ""}
update = normalize(state)
print(update)
# 오른쪽 딕셔너리의 키만 갱신하므로 입력 원문 query가 유지된다.
state = {**state, **update}
state = {**state, **answer(state)}
print(state)

"""2교시 Intermediate | count는 교체하고 trace는 누적하며 두 종류의 이벤트를 읽습니다. (교안 17~27쪽 · 완성 예제)"""

from operator import add
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class ReplaceState(TypedDict):
    count: int
    trace: list[str]


class State(TypedDict):
    # count는 Node가 이미 1을 더한 값이므로 이전 count를 또 더하면 중복 집계됩니다.
    # trace만 기존 목록에 새 기록을 붙여야 합니다.
    count: int
    trace: Annotated[list[str], add]


def node_a(state: dict) -> dict:
    # 갱신할 정수는 합산 결과를 보내고, 누적할 목록은 새 항목만 보냅니다.
    return {"count": state["count"] + 1, "trace": ["A"]}


def node_b(state: dict) -> dict:
    # A의 결과가 병합된 뒤 B가 호출됩니다. 2를 고정하면 시작값이 달라진 경우 틀립니다.
    return {"count": state["count"] + 1, "trace": ["B"]}


def build_graph(schema):
    builder = StateGraph(schema)
    builder.add_node("A", node_a)
    builder.add_node("B", node_b)
    builder.add_edge(START, "A")
    builder.add_edge("A", "B")
    builder.add_edge("B", END)
    return builder.compile()


def observe(graph, initial: State) -> None:
    # stream()을 두 번 호출하면 그래프도 두 번 실행됩니다. 한 번에 두 결과를 보려면 stream_mode에 목록을 넘깁니다.
    # stream은 순서대로 소비하는 반복자입니다. 짧은 예제라 list로 저장해 마지막 항목도 확인합니다.
    # 실제 API가 붙은 Graph에서 두 번 실행하면 외부 호출도 두 번 발생할 수 있습니다.
    updates = list(graph.stream(initial, stream_mode="updates"))
    values = list(graph.stream(initial, stream_mode="values"))

    for mode, events in [("updates", updates), ("values", values)]:
        for event in events:
            print(mode, event)
    assert updates == [{"A": {"count": 1, "trace": ["A"]}},
                       {"B": {"count": 2, "trace": ["B"]}}]
    assert values[-1] == {"count": 2, "trace": ["A", "B"]}


if __name__ == "__main__":
    initial: State = {"count": 0, "trace": []}
    replaced = build_graph(ReplaceState).invoke(initial)
    graph = build_graph(State)
    appended = graph.invoke(initial)
    print("교체", replaced, "→ 누적", appended)
    assert replaced == {"count": 2, "trace": ["B"]}
    assert appended == {"count": 2, "trace": ["A", "B"]}
    observe(graph, initial)
    assert graph.invoke({"count": 5, "trace": []}) == {"count": 7, "trace": ["A", "B"]}
    print("[PASS] count는 두 번 증가하고 trace에는 이번 요청의 A와 B만 남았습니다.")

"""2교시 Advanced | 중복 기록을 재현하고 Node 반환값과 병합 후 상태로 원인을 찾습니다. (교안 17~27쪽 · 완성 예제)

같은 입력에서 B가 보낸 값과 최종 trace를 대조하면 A가 두 번 기록되는 이유를 찾을 수 있습니다.
모든 Node는 메모리에서만 동작합니다. stream 시연에도 외부 호출이 발생하지 않습니다.
"""

from operator import add
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class ReplaceState(TypedDict):
    count: int
    trace: list[str]


class State(TypedDict):
    # 정수는 Node에서 증가시킵니다. trace의 연결은 Graph 런타임에 맡깁니다.
    count: int
    trace: Annotated[list[str], add]


def node_a(state: dict) -> dict:
    # 이전 기록을 직접 고치면 같은 입력으로 실험할 때 조건이 달라집니다.
    return {"count": state["count"] + 1, "trace": ["A"]}


def duplicated_b(state: dict) -> dict:
    # 중복 재현용 함수입니다. B가 ["A", "B"]를 보내면 add가 기존 ["A"]를 앞에 또 붙입니다.
    return {"count": state["count"] + 1, "trace": state["trace"] + ["B"]}


def node_b(state: dict) -> dict:
    # set이나 중복 제거 필터를 쓰면 정상적인 재시도 기록까지 사라집니다.
    return {"count": state["count"] + 1, "trace": ["B"]}


def build_graph(schema, second_node):
    # 등록명을 동일하게 두면 이벤트의 키는 그대로이고, 두 B 함수의 반환값만 달라집니다.
    builder = StateGraph(schema)
    builder.add_node("A", node_a)
    builder.add_node("B", second_node)
    builder.add_edge(START, "A")
    builder.add_edge("A", "B")
    builder.add_edge("B", END)
    return builder.compile()


def inspect_run(graph, initial: State) -> tuple[list, list]:
    # 기본 v1 형식에서 모드를 여러 개 지정하면 (모드 이름, 데이터) 쌍이 나옵니다.
    # 같은 실행에서 관찰하면 두 번 실행할 때 결과가 달라지는 문제를 피할 수 있습니다.
    updates, values = [], []
    for mode, payload in graph.stream(initial, stream_mode=["updates", "values"]):
        if mode == "updates":
            updates.append(payload)
        elif mode == "values":
            values.append(payload)
    return updates, values


def main() -> None:
    initial: State = {"count": 0, "trace": []}
    replaced = build_graph(ReplaceState, node_b)
    broken = build_graph(State, duplicated_b)
    fixed = build_graph(State, node_b)
    baseline = replaced.invoke(initial)
    broken_updates, broken_values = inspect_run(broken, initial)
    fixed_updates, fixed_values = inspect_run(fixed, initial)
    print("교체 결과", baseline)
    for name, changes, states in [("결함 재현", broken_updates, broken_values),
                                  ("수정 후", fixed_updates, fixed_values)]:
        print(name, "updates", changes)
        print(name, "values", states)

    assert baseline == {"count": 2, "trace": ["B"]}
    # B의 반환값과 누적된 결과를 함께 검사하면 잘못된 입력과 병합 오류를 구분할 수 있습니다.
    assert broken_updates[-1]["B"]["trace"] == ["A", "B"]
    assert fixed_updates[-1]["B"]["trace"] == ["B"]
    assert broken_values[-1] == {"count": 2, "trace": ["A", "A", "B"]}
    assert fixed_values[-1] == {"count": 2, "trace": ["A", "B"]}

    # 같은 모양의 기록도 출발 상태에 따라 정상일 수 있습니다. 매 요청의 입력과 출력을 함께 검증합니다.
    seeded = fixed.invoke({"count": 5, "trace": ["A"]})
    fresh = fixed.invoke(initial)
    assert seeded == {"count": 7, "trace": ["A", "A", "B"]}
    assert fresh == {"count": 2, "trace": ["A", "B"]}
    assert initial == {"count": 0, "trace": []}
    print("[PASS] 결함 재현, 정상 누적, 기존 기록 유지, 요청 간 독립성")


if __name__ == "__main__":
    main()

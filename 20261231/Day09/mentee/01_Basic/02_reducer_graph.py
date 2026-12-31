"""2교시 Basic | 같은 Node 두 개에 다른 trace 병합 규칙을 적용합니다. (교안 17~27쪽 · 완성 예제)"""

from operator import add
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class ReplaceState(TypedDict):
    # 따로 병합 규칙을 주지 않으면 이 순차 Graph에서는 새 값이 이전 목록을 교체합니다.
    trace: list[str]


class AppendState(TypedDict):
    # add는 두 목록을 이어 붙입니다. 기록이 한 건이어도 목록으로 반환합니다.
    # add(["A"], ["B"]) → ["A", "B"]
    trace: Annotated[list[str], add]


def node_a(state: dict) -> dict:
    return {"trace": ["A"]}


def node_b(state: dict) -> dict:
    # B가 ["A", "B"]를 보내면 기존 ["A"]와 합쳐져 ["A", "A", "B"]가 됩니다.
    # B는 이번에 추가할 ["B"]만 돌려줍니다.
    return {"trace": ["B"]}


def build_graph(schema):
    # 노드와 실행 순서는 같고 trace를 합치는 규칙만 다릅니다.
    builder = StateGraph(schema)
    builder.add_node("A", node_a)
    builder.add_node("B", node_b)
    builder.add_edge(START, "A")
    builder.add_edge("A", "B")
    builder.add_edge("B", END)
    return builder.compile()


if __name__ == "__main__":
    replaced = build_graph(ReplaceState).invoke({"trace": []})
    graph = build_graph(AppendState)
    appended = graph.invoke({"trace": []})
    print("교체", replaced, "→ 누적", appended)
    assert replaced["trace"] == ["B"]
    assert appended["trace"] == ["A", "B"]

    # stream을 호출할 때마다 Graph를 새로 실행합니다. 상태를 바꾸는 외부 API는 연결하지 않습니다.
    # updates는 노드가 보낸 변경값, values는 그 값이 반영된 전체 상태입니다.
    for mode in ("updates", "values"):
        for event in graph.stream({"trace": []}, stream_mode=mode):
            print(mode, event)

    # 빈 목록으로 다시 시작하면 지난번 기록이 붙지 않습니다.
    assert graph.invoke({"trace": []}) == appended
    print("[PASS] 교체와 누적의 차이, 새 요청의 독립성을 확인했습니다.")

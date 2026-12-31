"""2교시 Basic | 두 Node를 연결해 원문 정리와 응답 생성을 차례로 수행합니다. (교안 17~27쪽)"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    query: str
    clean: str
    answer: str


def normalize(state: State) -> dict:
    # 1교시 echo의 입력을 확장합니다. 원문을 남겨 두고 clean에만 정리한 값을 담습니다.
    return {"clean": state["query"].strip()}


def answer(state: State) -> dict:
    # 이 Node보다 먼저 normalize가 실행되어야 clean이 채워집니다.
    return {"answer": "접수: " + state["clean"]}


def build_graph():
    builder = StateGraph(State)
    # 해설 20261231-B-02-01 · 두 개의 Node 등록
    # add_node의 첫 인수는 간선이 참조할 이름, 둘째는 실행할 함수다. 여기서 respond가 호출하는 함수는 answer다.
    # answer에 괄호를 붙이면 등록하려는 시점에 함수가 실행된다. 입력은 나중에 그래프가 넘긴다.
    # BEGIN 20261231-B-02-01
    builder.add_node("normalize", normalize)
    builder.add_node("respond", answer)
    # END 20261231-B-02-01

    # 해설 20261231-B-02-02 · 시작부터 종료까지 세 개의 Edge 연결
    # normalize가 clean을 채운 뒤에야 respond가 그 값을 읽을 수 있다. 이 순서를 add_edge의 출발점과 도착점으로 정한다.
    # START와 END 사이에서 실제로 실행되는 노드는 normalize와 respond 두 개뿐이다.
    # BEGIN 20261231-B-02-02
    builder.add_edge(START, "normalize")
    builder.add_edge("normalize", "respond")
    builder.add_edge("respond", END)
    # END 20261231-B-02-02
    # Graph 제작이 끝나면 compile을 호출합니다. 입력값은 이후 invoke로 전달합니다.
    return builder.compile()


if __name__ == "__main__":
    graph = build_graph()
    # draw_mermaid()는 위에서 연결한 간선을 화살표로 표시합니다.
    print(graph.get_graph().draw_mermaid())
    for text in ["  보고서 조회 ", " 전력 예측 "]:
        result = graph.invoke({"query": text, "clean": "", "answer": ""})
        print("최종 상태", result)
        assert result == {"query": text, "clean": text.strip(), "answer": "접수: " + text.strip()}
    print("[PASS] START → normalize → respond → END")

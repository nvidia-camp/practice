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
    # TODO 20261231-B-02-01 · 두 개의 Node 등록
    # builder.add_node(등록명, 함수)로 두 노드를 등록하세요.
    # "normalize"에는 normalize를, "respond"에는 answer를 연결합니다.
    # 두 번째 인수에는 괄호 없이 함수 이름만 씁니다.
    # BEGIN 20261231-B-02-01
    raise NotImplementedError("20261231-B-02-01")
    # END 20261231-B-02-01

    # TODO 20261231-B-02-02 · 시작부터 종료까지 세 개의 Edge 연결
    # builder.add_edge(출발점, 도착점)로 아래 경로의 세 간선을 연결하세요.
    # START → "normalize" → "respond" → END
    # START와 END에는 가져온 상수를, 두 노드에는 등록명을 씁니다.
    # BEGIN 20261231-B-02-02
    raise NotImplementedError("20261231-B-02-02")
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

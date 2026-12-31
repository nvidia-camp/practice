"""2교시 Advanced | 요청 처리 함수와 Graph 조립을 분리하고 재사용을 검증합니다. (교안 17~27쪽)

단일 파일 안에서 함수를 분리하여 각 함수와 Graph를 따로 검사합니다.
5교시에는 이 책임을 모듈별로 나누어 관리합니다.
"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    task: str
    query: str
    clean: str
    error: str
    answer: str


def validate(state: State) -> dict:
    # 해설 20261231-A-02-01 · 업무와 요청 검증을 독립 Node로 분리
    # 업무를 먼저 검사하면 미지원 업무와 빈 문장이 함께 들어왔을 때도 오류가 일관된다. 이 경우에는 unsupported_task가 남는다.
    # 검증 노드가 error만 기록하므로 다음 노드에서는 같은 조건을 반복할 필요가 없다.
    # BEGIN 20261231-A-02-01
    if state["task"] not in ("report", "power"):
        return {"error": "unsupported_task"}
    if not state["query"].strip():
        return {"error": "empty_query"}
    return {"error": ""}
    # END 20261231-A-02-01


def normalize(state: State) -> dict:
    # 해설 20261231-A-02-02 · 검증을 통과한 문장만 정리
    # 고정 간선을 따라가면 검증에 실패한 요청도 normalize에 도착한다. error가 있으면 clean을 비워 잘못된 문장이 쓰이지 않게 한다.
    # task와 query에는 원본이 남아 어떤 요청이 거절됐는지 확인할 수 있다.
    # BEGIN 20261231-A-02-02
    return {"clean": "" if state["error"] else state["query"].strip()}
    # END 20261231-A-02-02


def answer(state: State) -> dict:
    # 해설 20261231-A-02-03 · 업무별 응답 구성
    # 응답 노드는 error가 있으면 그 이유를 알려 주고, 없으면 업무와 정리된 문장이 들어간 접수 문구를 만든다.
    # 여기서 확인할 수 있는 것은 접수 결과까지다. 전력 예측이나 보고서 조회는 아직 실행하지 않았다.
    # BEGIN 20261231-A-02-03
    if state["error"]:
        return {"answer": "입력 오류: " + state["error"]}
    return {"answer": f'[{state["task"]}] 접수: {state["clean"]}'}
    # END 20261231-A-02-03


def build_graph():
    builder = StateGraph(State)
    # 해설 20261231-A-02-04 · 독립 함수 세 개를 Graph에 등록
    # 노드를 등록할 때는 요청 데이터가 없다. 함수 자체를 넘겨 두면 실행 시점에 각 노드가 직전 단계까지의 상태를 받는다.
    # 그래프에서 응답 노드를 찾을 때는 함수명 answer가 아니라 등록명 respond를 사용한다.
    # BEGIN 20261231-A-02-04
    builder.add_node("validate", validate)
    builder.add_node("normalize", normalize)
    builder.add_node("respond", answer)
    # END 20261231-A-02-04

    # 해설 20261231-A-02-05 · 고정 경로를 구성한 후 컴파일
    # 검증 → 정리 → 응답의 의존 관계를 고정 간선 네 개로 표현한다. 오류 입력도 같은 노드를 거치며 반환하는 값만 달라진다.
    # compile() 결과를 돌려주면 호출자가 같은 그래프에 새 입력을 넣어 여러 번 실행할 수 있다.
    # BEGIN 20261231-A-02-05
    builder.add_edge(START, "validate")
    builder.add_edge("validate", "normalize")
    builder.add_edge("normalize", "respond")
    builder.add_edge("respond", END)
    return builder.compile()
    # END 20261231-A-02-05


def check_topology(graph) -> None:
    diagram = graph.get_graph()
    print(diagram.draw_mermaid())
    expected = {(START, "validate"), ("validate", "normalize"),
                ("normalize", "respond"), ("respond", END)}
    # 해설 20261231-A-02-06 · 그림과 실제 Edge 대조
    # 간선을 (출발점, 도착점)으로 비교하면 등록 순서가 달라도 누락되거나 반대로 연결된 구간을 찾을 수 있다.
    # 집합은 중복을 없애므로 원래 간선 수도 함께 검사한다. 기대한 연결 네 개가 각각 한 번씩 있어야 한다.
    # BEGIN 20261231-A-02-06
    actual = {(edge.source, edge.target) for edge in diagram.edges}
    assert actual == expected and len(diagram.edges) == len(expected), actual
    # END 20261231-A-02-06


def main() -> None:
    graph = build_graph()
    check_topology(graph)

    # 같은 Graph에 정상 → 실패 → 실패 → 정상 순으로 요청해 직전의 오류가 섞이는지 봅니다.
    cases = [
        ("report", "  보고서 조회 ", "", "[report] 접수: 보고서 조회"),
        ("power", "  ", "empty_query", "입력 오류: empty_query"),
        ("weather", "오늘 날씨", "unsupported_task", "입력 오류: unsupported_task"),
        ("power", " 전력 예측", "", "[power] 접수: 전력 예측"),
    ]
    for task, text, error, expected_answer in cases:
        initial: State = {"task": task, "query": text, "clean": "", "answer": "", "error": ""}
        # 현재 State는 키별 교체 규칙만 사용하므로 사전 병합으로 독립적인 검산이 가능합니다.
        manual = initial.copy()
        for node in (validate, normalize, answer):
            manual = {**manual, **node(manual)}
        output = graph.invoke(initial)
        assert output == manual
        print("입력", initial, "→ 최종", output)
        assert output == {"task": task, "query": text, "error": error,
                          "clean": "" if error else text.strip(), "answer": expected_answer}
    print("[PASS] Edge 4개와 독립 요청 4건의 처리 결과를 확인했습니다.")


if __name__ == "__main__":
    main()

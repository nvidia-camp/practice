"""2교시 Intermediate | 세 Node와 고정 Edge로 정상 응답과 입력 오류를 표현합니다. (교안 17~27쪽)"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    query: str
    clean: str
    answer: str
    error: str


def validate(state: State) -> dict:
    # 해설 20261231-I-02-01 · 빈 요청의 검증 결과 반환
    # 공백만 있는 문자열도 그대로 검사하면 참이다. strip()을 거쳐야 "   "와 ""를 같은 빈 요청으로 처리할 수 있다.
    # 검사 결과를 error 하나에 남기면 뒤의 노드가 원문을 다시 검사할 필요가 없다.
    # BEGIN 20261231-I-02-01
    return {"error": "" if state["query"].strip() else "empty_query"}
    # END 20261231-I-02-01


def normalize(state: State) -> dict:
    # 1교시의 정리 함수를 그대로 사용합니다. 공백만 있는 입력은 빈 문자열이 됩니다.
    return {"clean": state["query"].strip()}


def answer(state: State) -> dict:
    # 해설 20261231-I-02-02 · 오류를 사용자 안내로 변환
    # 이 그래프는 빈 요청도 respond까지 온다. error를 먼저 봐야 내용 없이 "접수: "만 표시하는 일을 막을 수 있다.
    # 정상 입력이면 정리한 clean을 접수 문구에 붙인다. 두 경우 모두 갱신하는 키는 answer뿐이다.
    # BEGIN 20261231-I-02-02
    if state["error"]:
        return {"answer": "요청을 입력하세요."}
    return {"answer": "접수: " + state["clean"]}
    # END 20261231-I-02-02


def build_graph():
    builder = StateGraph(State)
    # 해설 20261231-I-02-03 · 검증·정리·응답 함수 등록
    # 간선은 등록된 이름을 참조한다. 응답 함수를 answer에서 다른 함수로 교체해도 등록명을 respond로 유지하면 같은 간선을 쓸 수 있다.
    # add_node에는 함수 자체를 넘긴다. 각 함수가 받을 상태는 실행 중에 정해진다.
    # BEGIN 20261231-I-02-03
    builder.add_node("validate", validate)
    builder.add_node("normalize", normalize)
    builder.add_node("respond", answer)
    # END 20261231-I-02-03

    # 해설 20261231-I-02-04 · 고정 Edge 구성과 컴파일
    # 입력이 정상일 때와 비어 있을 때 모두 같은 네 간선을 지난다. 두 경우의 차이는 validate에서 정한 error 값이다.
    # compile()이 반환한 그래프로 여러 요청을 처리한다. draw_mermaid()의 화살표를 따라 각 단계의 순서를 확인할 수 있다.
    # BEGIN 20261231-I-02-04
    builder.add_edge(START, "validate")
    builder.add_edge("validate", "normalize")
    builder.add_edge("normalize", "respond")
    builder.add_edge("respond", END)
    return builder.compile()
    # END 20261231-I-02-04


if __name__ == "__main__":
    graph = build_graph()
    print(graph.get_graph().draw_mermaid())
    for text in ["  보고서 조회 ", "   ", " 전력 예측 "]:
        result = graph.invoke({"query": text, "clean": "", "answer": "", "error": ""})
        print("최종 상태", result)
        expected = text.strip()
        assert result["query"] == text and result["clean"] == expected
        assert result["error"] == ("" if expected else "empty_query")
        assert result["answer"] == ("접수: " + expected if expected else "요청을 입력하세요.")
    print("[PASS] 빈 요청은 안내 문구로 처리하고, 다음 요청은 정상 접수합니다.")

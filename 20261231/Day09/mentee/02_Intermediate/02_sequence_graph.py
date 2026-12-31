"""2교시 Intermediate | 세 Node와 고정 Edge로 정상 응답과 입력 오류를 표현합니다. (교안 17~27쪽)"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    query: str
    clean: str
    answer: str
    error: str


def validate(state: State) -> dict:
    # TODO 20261231-I-02-01 · 빈 요청의 검증 결과 반환
    # state의 query에서 양끝 공백을 지운 뒤 남은 내용이 있는지 검사하세요.
    # 내용이 없으면 error에 "empty_query", 있으면 빈 문자열을 넣습니다.
    # 원문은 건드리지 않고 error 키만 담은 딕셔너리를 반환합니다.
    # BEGIN 20261231-I-02-01
    raise NotImplementedError("20261231-I-02-01")
    # END 20261231-I-02-01


def normalize(state: State) -> dict:
    # 1교시의 정리 함수를 그대로 사용합니다. 공백만 있는 입력은 빈 문자열이 됩니다.
    return {"clean": state["query"].strip()}


def answer(state: State) -> dict:
    # TODO 20261231-I-02-02 · 오류를 사용자 안내로 변환
    # error가 있으면 "요청을 입력하세요.", 없으면 "접수: " 뒤에 clean을 붙여 응답을 만드세요.
    # 두 경우 모두 answer 키만 담은 딕셔너리를 반환합니다.
    # BEGIN 20261231-I-02-02
    raise NotImplementedError("20261231-I-02-02")
    # END 20261231-I-02-02


def build_graph():
    builder = StateGraph(State)
    # TODO 20261231-I-02-03 · 검증·정리·응답 함수 등록
    # builder.add_node에 등록명과 함수 자체를 넘겨 세 노드를 등록하세요.
    # "validate"에는 validate, "normalize"에는 normalize, "respond"에는 answer를 연결합니다.
    # BEGIN 20261231-I-02-03
    raise NotImplementedError("20261231-I-02-03")
    # END 20261231-I-02-03

    # TODO 20261231-I-02-04 · 고정 Edge 구성과 컴파일
    # builder.add_edge로 START → "validate" → "normalize" → "respond" → END를 연결하세요.
    # 네 간선을 모두 만든 뒤 builder.compile()의 결과를 반환합니다.
    # 실행하면 출력되는 Mermaid 텍스트에서 네 화살표를 확인하세요.
    # BEGIN 20261231-I-02-04
    raise NotImplementedError("20261231-I-02-04")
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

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
    # TODO 20261231-A-02-01 · 업무와 요청 검증을 독립 Node로 분리
    # task가 "report"와 "power" 중 어느 쪽도 아니면 error에 "unsupported_task"를 넣으세요.
    # 허용된 업무에서 query가 공백뿐이거나 비었으면 "empty_query", 정상이면 빈 문자열입니다.
    # 두 입력은 문자열입니다. error 키 하나만 담은 딕셔너리를 반환합니다.
    # BEGIN 20261231-A-02-01
    raise NotImplementedError("20261231-A-02-01")
    # END 20261231-A-02-01


def normalize(state: State) -> dict:
    # TODO 20261231-A-02-02 · 검증을 통과한 문장만 정리
    # error가 비어 있을 때만 query 양끝 공백을 제거한 값을 clean에 넣으세요.
    # 오류가 있으면 원문에 내용이 있어도 clean은 빈 문자열입니다. clean만 새 딕셔너리로 반환합니다.
    # BEGIN 20261231-A-02-02
    raise NotImplementedError("20261231-A-02-02")
    # END 20261231-A-02-02


def answer(state: State) -> dict:
    # TODO 20261231-A-02-03 · 업무별 응답 구성
    # error가 있으면 "입력 오류: " 뒤에 코드를, 없으면 "[업무] 접수: 정제문"에 task와 clean을 넣으세요.
    # answer 키만 담은 딕셔너리를 반환합니다. 전력 요청의 접수 문구는 "[power] 접수: 전력 예측"입니다.
    # 이 단계에서는 접수 문구만 만듭니다. 외부 호출은 없습니다.
    # BEGIN 20261231-A-02-03
    raise NotImplementedError("20261231-A-02-03")
    # END 20261231-A-02-03


def build_graph():
    builder = StateGraph(State)
    # TODO 20261231-A-02-04 · 독립 함수 세 개를 Graph에 등록
    # builder.add_node(등록명, 함수)로 세 노드를 등록하세요.
    # validate, normalize, answer 함수를 차례로 "validate", "normalize", "respond"에 연결합니다.
    # 두 번째 인수에는 함수 자체를 넘깁니다.
    # BEGIN 20261231-A-02-04
    raise NotImplementedError("20261231-A-02-04")
    # END 20261231-A-02-04

    # TODO 20261231-A-02-05 · 고정 경로를 구성한 후 컴파일
    # builder.add_edge로 START → "validate" → "normalize" → "respond" → END를 연결하세요.
    # START와 END에는 가져온 상수를 씁니다. 네 간선을 만든 뒤 builder.compile()의 결과를 반환합니다.
    # 이 함수에서는 invoke를 호출하지 않습니다.
    # BEGIN 20261231-A-02-05
    raise NotImplementedError("20261231-A-02-05")
    # END 20261231-A-02-05


def check_topology(graph) -> None:
    diagram = graph.get_graph()
    print(diagram.draw_mermaid())
    expected = {(START, "validate"), ("validate", "normalize"),
                ("normalize", "respond"), ("respond", END)}
    # TODO 20261231-A-02-06 · 그림과 실제 Edge 대조
    # diagram.edges에서 각 간선의 source와 target을 읽어 (출발점, 도착점) 튜플의 집합을 actual에 담으세요.
    # actual과 expected가 같은지, 원래 간선 수도 네 개인지 assert로 확인합니다.
    # BEGIN 20261231-A-02-06
    raise NotImplementedError("20261231-A-02-06")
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

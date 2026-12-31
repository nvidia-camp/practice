"""3교시 · Basic | 요청에 따라 서로 다른 두 업무 중 하나를 실행합니다. (교안 28~37쪽)

trace에는 분류한 뒤 실제로 실행한 노드만 남습니다.
보고서 조회와 전력 예측은 모두 모의 함수로 처리합니다.
"""
from operator import add
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    query: str
    task: str
    answer: str
    # 각 노드는 자기 이름만 보내고 add가 기존 trace에 이어 붙입니다.
    trace: Annotated[list[str], add]


def classify(state: State) -> dict:
    """문장에서 업무를 찾습니다. 분류 결과는 다음 함수가 읽을 수 있게 반환합니다."""
    text = state["query"].strip()
    # TODO 20261231-B-03-01 · 두 업무를 구분하고 모호한 요청 거르기
    # 양끝 공백을 지운 text를 읽고 다음 기준에 따라 task에 업무 이름을 저장하세요.
    # '보고서'와 '전력'이 모두 있으면 'unsupported', 하나만 있으면 각각 'report', 'power'입니다.
    # 둘 다 없으면 '기능'이나 '안내'가 있는지 봅니다. 있으면 'help', 나머지는 'unsupported'입니다.
    # BEGIN 20261231-B-03-01
    raise NotImplementedError("20261231-B-03-01")
    # END 20261231-B-03-01

    # help와 unsupported의 안내 문구는 classify에서 만듭니다.
    # 이때는 별도 업무 노드를 거치지 않고 END로 이동합니다.
    notices = {
        "help": "보고서 조회 또는 전력 예측을 요청하세요.",
        "unsupported": "지원하는 업무를 한 번에 하나씩 요청하세요.",
    }
    return {"task": task, "answer": notices.get(task, ""), "trace": ["classify"]}


def choose(state: State) -> str:
    # classify가 돌려준 task가 이미 State에 반영된 시점입니다.
    # 조건 함수의 반환값은 경로를 고르는 키이므로 별도 노드로 등록하지 않습니다.
    return state["task"]


def report(state: State) -> dict:
    return {"answer": "[모의] 보고서 조회", "trace": ["report"]}


def power(state: State) -> dict:
    return {"answer": "[모의] 전력 예측", "trace": ["power"]}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("classify", classify)
    builder.add_node("report", report)
    builder.add_node("power", power)
    builder.add_edge(START, "classify")
    # TODO 20261231-B-03-02 · 선택한 업무에만 조건부 간선 연결하기
    # builder.add_conditional_edges에 출발점 'classify', 함수 choose, 경로 딕셔너리를 넘기세요.
    # 'report'와 'power'는 같은 이름의 노드로, 'help'와 'unsupported'는 END 상수로 연결합니다.
    # '전력 예측'의 trace는 classify → power, '오늘 날씨'의 trace는 classify 하나입니다.
    # BEGIN 20261231-B-03-02
    raise NotImplementedError("20261231-B-03-02")
    # END 20261231-B-03-02
    # 두 업무는 실행 뒤 반드시 종료되므로 고정 간선으로 연결합니다.
    builder.add_edge("report", END)
    builder.add_edge("power", END)
    return builder.compile()


if __name__ == "__main__":
    graph = build_graph()
    cases = [
        ("보고서 조회", "report", ["classify", "report"]),
        ("전력 예측", "power", ["classify", "power"]),
        ("기능 안내", "help", ["classify"]),
        ("보고서 조회와 전력 예측", "unsupported", ["classify"]),
        ("오늘 날씨", "unsupported", ["classify"]),
    ]
    for query, expected, path in cases:
        result = graph.invoke({"query": query, "task": "", "answer": "", "trace": []})
        print(query, "→", result["task"], "|", result["trace"], "|", result["answer"])
        assert result["task"] == expected, query
        assert result["trace"] == path and result["answer"], query
    print("5개 요청 확인 완료 · 업무 노드는 요청당 최대 1개만 실행했습니다.")

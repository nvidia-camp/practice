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
    # 해설 20261231-B-03-01 · 두 업무를 구분하고 모호한 요청 거르기
    # "보고서 조회와 전력 예측"에는 두 키워드가 모두 있다. 보고서부터 검사하면 전력 요청이 묻힌다.
    # 복합 요청을 먼저 걸러낸 뒤 단일 업무를 찾는다. 둘 다 없을 때만 기능 안내인지 살핀다.
    # BEGIN 20261231-B-03-01
    if "보고서" in text and "전력" in text:
        task = "unsupported"
    elif "보고서" in text:
        task = "report"
    elif "전력" in text:
        task = "power"
    elif "기능" in text or "안내" in text:
        task = "help"
    else:
        task = "unsupported"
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
    # 해설 20261231-B-03-02 · 선택한 업무에만 조건부 간선 연결하기
    # classify가 갱신한 task를 choose가 읽는다. 세 번째 인수는 이 반환값과 실제 목적지를 연결한다.
    # Basic은 안내 문장을 classify에서 이미 작성한다. help와 unsupported는 바로 END로 가므로 trace에는 classify만 남는다.
    # BEGIN 20261231-B-03-02
    builder.add_conditional_edges(
        "classify", choose,
        {"report": "report", "power": "power", "help": END, "unsupported": END},
    )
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

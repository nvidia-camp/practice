"""3교시 · Intermediate | 분류 결과에 따라 네 경로 중 하나를 선택합니다. (교안 28~37쪽)

같은 요청의 분류 결과(task)와 실제 실행 이력(trace)을 별도로 검증합니다.
네 경로 모두 외부 요청 없이 실행합니다.
"""
from operator import add
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph


Task = Literal["report", "power", "help", "unsupported"]


class State(TypedDict):
    query: str
    task: Task
    answer: str
    trace: Annotated[list[str], add]


def classify(state: State) -> dict:
    # 해설 20261231-I-03-01 · 모호한 요청을 포함한 네 가지 업무 분류
    # 두 키워드를 따로 검사해 두면 복합 요청을 먼저 거를 수 있다. 업무 단어가 없을 때만 기능 안내인지 본다.
    # 분류 결과는 task로 넘기고 trace에는 classify만 남긴다. 실제 업무의 이름은 그 노드가 실행될 때 붙는다.
    # BEGIN 20261231-I-03-01
    text = state["query"].strip()
    has_report = "보고서" in text
    has_power = "전력" in text
    task: Task
    if has_report and has_power:
        task = "unsupported"
    elif has_report:
        task = "report"
    elif has_power:
        task = "power"
    elif "안내" in text or "기능" in text:
        task = "help"
    else:
        task = "unsupported"
    return {"task": task, "trace": ["classify"]}
    # END 20261231-I-03-01


def choose(state: State) -> Task:
    # 해설 20261231-I-03-02 · 분류와 다음 경로 선택 분리
    # choose가 받는 상태에는 classify의 결과가 이미 반영돼 있다. 여기서 다시 분류하면 저장된 판단과 실제 경로가 달라질 수 있다.
    # 반환값은 목적지를 찾는 문자열이다. choose는 조건 함수이므로 trace에 이름을 더하지 않는다.
    # BEGIN 20261231-I-03-02
    return state["task"]
    # END 20261231-I-03-02


def report(state: State) -> dict:
    return {"answer": "[모의] 보고서 조회", "trace": ["report"]}


def power(state: State) -> dict:
    return {"answer": "[모의] 전력 예측", "trace": ["power"]}


def help_node(state: State) -> dict:
    return {"answer": "보고서 조회와 전력 예측을 지원합니다.", "trace": ["help"]}


def unsupported(state: State) -> dict:
    # 해설 20261231-I-03-03 · 모호한 요청의 종료 응답 작성
    # 지원하지 않는 문장과 복합 요청 모두 이 노드에서 끝난다. 어느 업무도 호출하지 않고 요청을 나눠 달라고 안내한다.
    # "오늘 날씨"의 trace가 classify → unsupported이면 보고서와 전력 노드를 모두 건너뛴 것이다.
    # BEGIN 20261231-I-03-03
    return {"answer": "지원하는 업무를 하나씩 요청하세요.", "trace": ["unsupported"]}
    # END 20261231-I-03-03


def build_graph():
    builder = StateGraph(State)
    builder.add_node("classify", classify)
    builder.add_edge(START, "classify")
    handlers = {"report": report, "power": power, "help": help_node, "unsupported": unsupported}
    # 해설 20261231-I-03-04 · 네 노드 등록과 분기 및 종료 연결
    # 등록과 경로 매핑에 같은 handlers를 쓰면 새 업무의 이름이 한쪽에서 빠질 일을 줄일 수 있다.
    # choose가 고른 노드만 실행되고 곧바로 END에 도달한다. 이 구성에서는 안내 요청도 trace 길이가 2다.
    # BEGIN 20261231-I-03-04
    for name, handler in handlers.items():
        builder.add_node(name, handler)
        builder.add_edge(name, END)
    builder.add_conditional_edges("classify", choose, {name: name for name in handlers})
    # END 20261231-I-03-04
    return builder.compile()


if __name__ == "__main__":
    graph = build_graph()
    cases = [
        ("보고서 조회", "report"),
        ("전력 예측", "power"),
        ("기능 안내", "help"),
        ("보고서 조회와 전력 예측", "unsupported"),
        ("오늘 날씨", "unsupported"),
        ("   ", "unsupported"),
    ]
    for query, expected in cases:
        result = graph.invoke({"query": query, "task": "unsupported", "trace": [], "answer": ""})
        print(repr(query), "→", result["task"], "|", result["trace"], "|", result["answer"])
        assert result["query"] == query and result["task"] == expected, query
        assert result["trace"] == ["classify", expected] and result["answer"].strip(), query
    print("공통 요청 5개와 공백 입력 검증 완료")

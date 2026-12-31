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
    # TODO 20261231-I-03-01 · 모호한 요청을 포함한 네 가지 업무 분류
    # state["query"]의 양끝 공백을 지운 뒤 task를 정하세요.
    # '보고서'와 '전력'이 모두 있으면 'unsupported', 하나만 있으면 각각 'report', 'power'입니다.
    # 두 단어가 없을 때 '기능'이나 '안내'가 있으면 'help', 그 외에는 빈 문장도 'unsupported'입니다.
    # task와 이번 방문을 기록한 trace 목록 ['classify']만 딕셔너리에 담아 반환합니다.
    # BEGIN 20261231-I-03-01
    raise NotImplementedError("20261231-I-03-01")
    # END 20261231-I-03-01


def choose(state: State) -> Task:
    # TODO 20261231-I-03-02 · 분류와 다음 경로 선택 분리
    # classify가 갱신한 state에서 task 값만 꺼내 문자열로 반환하세요.
    # query를 다시 분류하거나 trace에 기록을 더하지 않습니다. 전력 업무의 반환값은 'power'입니다.
    # BEGIN 20261231-I-03-02
    raise NotImplementedError("20261231-I-03-02")
    # END 20261231-I-03-02


def report(state: State) -> dict:
    return {"answer": "[모의] 보고서 조회", "trace": ["report"]}


def power(state: State) -> dict:
    return {"answer": "[모의] 전력 예측", "trace": ["power"]}


def help_node(state: State) -> dict:
    return {"answer": "보고서 조회와 전력 예측을 지원합니다.", "trace": ["help"]}


def unsupported(state: State) -> dict:
    # TODO 20261231-I-03-03 · 모호한 요청의 종료 응답 작성
    # 두 업무를 함께 요청하거나 지원하지 않는 문장이 오면 한 번에 하나씩 요청하도록 안내하세요.
    # 반환할 딕셔너리에 안내문을 담은 answer와 ['unsupported']를 담은 trace만 넣습니다.
    # 이 경로에서는 report와 power가 모두 실행되지 않아야 합니다.
    # BEGIN 20261231-I-03-03
    raise NotImplementedError("20261231-I-03-03")
    # END 20261231-I-03-03


def build_graph():
    builder = StateGraph(State)
    builder.add_node("classify", classify)
    builder.add_edge(START, "classify")
    handlers = {"report": report, "power": power, "help": help_node, "unsupported": unsupported}
    # TODO 20261231-I-03-04 · 네 노드 등록과 분기 및 종료 연결
    # handlers.items()에서 이름과 함수를 꺼내 builder.add_node로 등록하고 각 노드를 END에 연결하세요.
    # add_conditional_edges에 'classify', choose, 경로 딕셔너리를 넘깁니다.
    # handlers의 각 이름을 같은 이름의 노드에 연결합니다. 안내 요청도 trace 길이가 2여야 합니다.
    # BEGIN 20261231-I-03-04
    raise NotImplementedError("20261231-I-03-04")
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

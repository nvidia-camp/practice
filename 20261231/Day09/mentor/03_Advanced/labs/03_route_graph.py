"""3교시 · Advanced | 분류기가 제안한 업무의 구조와 의미를 각각 검증합니다. (교안 28~37쪽)

검증 순서는 입력 문장의 업무 확인 → 제안 검증 → 허용된 노드 하나 실행입니다.
기본 분류기는 규칙 기반입니다. 잘못된 제안은 별도의 모의 함수로 재현합니다.
LLM, 보고서 DB, 전력 예측 API에 접속하지 않습니다.
"""
from collections.abc import Callable
from operator import add
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, ValidationError


Task = Literal["report", "power", "help", "unsupported"]
Proposer = Callable[[str], object]


class RouteDecision(BaseModel):
    # TypedDict와 달리 model_validate()를 호출하면 실행 중에 필드와 값을 검사합니다.
    # extra="forbid"는 task 외에 분류기가 임의로 넣은 인수까지 전달되는 일을 막습니다.
    model_config = ConfigDict(extra="forbid")
    task: Task


class State(TypedDict):
    query: str
    task: Task
    reason: str
    answer: str
    trace: Annotated[list[str], add]


def local_policy(text: str) -> Task:
    # 해설 20261231-A-03-01 · 문장으로 허용할 업무 결정하기
    # 두 업무가 섞였을 때는 먼저 보이는 단어를 근거로 임의의 업무를 실행하지 않도록 unsupported로 돌린다.
    # 이 함수의 결과가 뒤에서 분류기의 제안을 대조할 기준이 된다. 업무 단어가 없을 때만 안내 여부를 판정한다.
    # BEGIN 20261231-A-03-01
    has_report = "보고서" in text
    has_power = "전력" in text
    if has_report and has_power:
        return "unsupported"
    if has_report:
        return "report"
    if has_power:
        return "power"
    if "안내" in text or "기능" in text:
        return "help"
    return "unsupported"
    # END 20261231-A-03-01


def propose_by_rule(text: str) -> dict:
    # 규칙으로 고른 업무를 분류기의 응답 형식에 맞춰 반환합니다.
    return {"task": local_policy(text)}


def validate_proposal(raw: object, allowed: Task) -> tuple[Task, str]:
    # 해설 20261231-A-03-02 · 스키마로 분류 결과 검증하기
    # model_validate는 실행 중에 필드와 값을 검사한다. 허용하지 않은 task나 누락된 필드, extra="forbid"에 걸린 추가 필드는 모두 거절된다.
    # 형식이 잘못된 제안은 schema_error로 끝낸다. 이 단계까지 통과해야 문장의 의도와 비교할 수 있다.
    # BEGIN 20261231-A-03-02
    try:
        candidate = RouteDecision.model_validate(raw).task
    except ValidationError:
        return "unsupported", "schema_error"
    # END 20261231-A-03-02

    # 해설 20261231-A-03-03 · 허용된 이름과 사용자 요청의 일치 여부 검사
    # 전력 요청에 report를 제안하면 허용된 이름이라 형식 검사에는 통과한다. 원문과 대조해야 mismatch를 찾을 수 있다.
    # 두 결과가 모두 unsupported라면 요청 자체가 불분명한 경우다. 이를 unclear로 기록해 제안 불일치와 구분한다.
    # BEGIN 20261231-A-03-03
    if candidate != allowed:
        return "unsupported", "mismatch"
    if candidate == "unsupported":
        return "unsupported", "unclear"
    return candidate, "accepted"
    # END 20261231-A-03-03


def choose(state: State) -> Task:
    # 이 함수가 읽는 task는 검증을 마친 경로 이름입니다.
    return state["task"]


def make_handler(name: Task, message: str):
    """노드마다 다른 등록명과 응답을 갖는 업무 함수를 생성합니다."""
    def handle(state: State) -> dict:
        # make_handler 호출마다 별개의 name과 message를 저장하므로 반복문이 끝난 뒤에도
        # 각 노드는 자신의 등록명을 유지합니다. trace의 기존 기록은 Reducer가 처리합니다.
        return {"answer": message, "trace": [name]}
    return handle


def build_graph(propose: Proposer = propose_by_rule):
    # propose에 모의 함수를 넘기면 연결을 바꾸지 않고 잘못된 분류 결과를 재현할 수 있습니다.
    def classify(state: State) -> dict:
        # 해설 20261231-A-03-04 · 제안자와 검증 함수를 분류 노드에 연결하기
        # 분류기와 내부 규칙에 같은 문장을 넘겨야 공백 처리 차이가 판단을 바꾸지 않는다.
        # 검증을 통과한 경로 또는 거절 경로를 task에 남기고 이유는 reason으로 구분한다. 원래 제안은 다음 노드에 넘기지 않는다.
        # BEGIN 20261231-A-03-04
        text = state["query"].strip()
        raw = propose(text)
        task, reason = validate_proposal(raw, local_policy(text))
        return {"task": task, "reason": reason, "trace": ["classify"]}
        # END 20261231-A-03-04

    messages: dict[Task, str] = {
        "report": "[모의] 보고서 조회",
        "power": "[모의] 전력 예측",
        "help": "보고서 조회와 전력 예측을 지원합니다.",
        "unsupported": "지원하는 업무를 한 번에 하나씩 요청하세요.",
    }
    builder = StateGraph(State)
    builder.add_node("classify", classify)
    builder.add_edge(START, "classify")
    # 해설 20261231-A-03-05 · 네 업무 노드 생성 및 종료 연결
    # make_handler를 부를 때마다 이름과 응답 문구를 기억하는 함수가 하나씩 만들어진다. 반복이 끝나도 각 노드는 자기 이름을 기록한다.
    # unsupported도 안내문을 만드는 노드이므로 네 노드 모두 응답을 작성한 다음 END에 연결한다.
    # BEGIN 20261231-A-03-05
    for name, message in messages.items():
        builder.add_node(name, make_handler(name, message))
        builder.add_edge(name, END)
    # END 20261231-A-03-05
    # 해설 20261231-A-03-06 · 허용 목록으로 조건부 간선 구성
    # messages의 키로 목적지를 한정하면 등록한 경로와 선택 가능한 경로가 일치한다. choose는 검증을 마친 task만 읽는다.
    # classify에 고정 간선을 더하면 선택하지 않은 업무까지 실행될 수 있다. 분류 후에는 조건부 간선 하나만 둔다.
    # BEGIN 20261231-A-03-06
    builder.add_conditional_edges("classify", choose, {name: name for name in messages})
    # END 20261231-A-03-06
    return builder.compile()


def check(graph, query: str, expected: Task, reason: str):
    result = graph.invoke({
        "query": query, "task": "unsupported", "trace": [], "reason": "", "answer": ""
    })
    print(repr(query), "→", result["task"], "|", result["reason"], "|", result["trace"])
    assert result["task"] == expected, query
    assert result["reason"] == reason, query
    # 포함 여부만 검사하면 두 노드가 모두 실행되어도 통과할 수 있어 목록 전체를 비교합니다.
    assert result["trace"] == ["classify", expected], query
    assert result["answer"].strip(), query


if __name__ == "__main__":
    graph = build_graph()
    for query, expected, reason in [
        ("보고서 조회", "report", "accepted"),
        ("전력 예측", "power", "accepted"),
        ("기능 안내", "help", "accepted"),
        ("보고서 조회와 전력 예측", "unsupported", "unclear"),
        ("오늘 날씨", "unsupported", "unclear"),
    ]:
        check(graph, query, expected, reason)

    print("제안자 교체 실험 · 구조 오류와 업무 불일치를 구분합니다.")
    for raw, reason in [
        ({"task": "weather"}, "schema_error"),
        ({"task": "power", "extra": 1}, "schema_error"),
        ({}, "schema_error"),
        ("power", "schema_error"),
        ({"task": "report"}, "mismatch"),
    ]:
        # 기본 인수에 이번 모의 응답을 묶어 각 함수가 해당 응답만 반환하게 합니다.
        graph = build_graph(lambda text, fixture=raw: fixture)
        check(graph, "전력 예측", "unsupported", reason)
    print("공통 요청 5개와 비정상 제안 5개 검증 완료")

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
    # TODO 20261231-A-03-01 · 문장으로 허용할 업무 결정하기
    # 정리된 text에 '보고서'와 '전력'이 모두 있으면 'unsupported', 하나만 있으면 각각 'report', 'power'를 반환하세요.
    # 둘 다 없을 때는 '기능'이나 '안내'가 있으면 'help', 나머지는 'unsupported'입니다.
    # BEGIN 20261231-A-03-01
    raise NotImplementedError("20261231-A-03-01")
    # END 20261231-A-03-01


def propose_by_rule(text: str) -> dict:
    # 규칙으로 고른 업무를 분류기의 응답 형식에 맞춰 반환합니다.
    return {"task": local_policy(text)}


def validate_proposal(raw: object, allowed: Task) -> tuple[Task, str]:
    # TODO 20261231-A-03-02 · 스키마로 분류 결과 검증하기
    # RouteDecision.model_validate(raw)로 원본 제안을 검사하고 결과의 task를 candidate에 담으세요.
    # ValidationError가 나면 ('unsupported', 'schema_error')를 바로 반환합니다.
    # task가 'weather'인 제안과 허용하지 않은 필드를 포함한 제안을 모두 거절해야 합니다.
    # BEGIN 20261231-A-03-02
    raise NotImplementedError("20261231-A-03-02")
    # END 20261231-A-03-02

    # TODO 20261231-A-03-03 · 허용된 이름과 사용자 요청의 일치 여부 검사
    # candidate가 local_policy로 구한 allowed와 다르면 ('unsupported', 'mismatch')를 반환하세요.
    # 둘 다 'unsupported'라면 ('unsupported', 'unclear'), 나머지는 (candidate, 'accepted')입니다.
    # '전력 예측'에 'report'가 제안되면 형식을 통과했어도 실행을 막습니다.
    # BEGIN 20261231-A-03-03
    raise NotImplementedError("20261231-A-03-03")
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
        # TODO 20261231-A-03-04 · 제안자와 검증 함수를 분류 노드에 연결하기
        # state["query"]의 양끝 공백을 지우고 같은 문장을 propose와 local_policy에 전달하세요.
        # 두 결과를 그 순서대로 validate_proposal에 넘겨 task와 reason을 받습니다.
        # task, reason, trace 목록 ['classify']만 담은 딕셔너리를 반환합니다. 원래 제안은 저장하지 않습니다.
        # BEGIN 20261231-A-03-04
        raise NotImplementedError("20261231-A-03-04")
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
    # TODO 20261231-A-03-05 · 네 업무 노드 생성 및 종료 연결
    # messages.items()의 각 name과 message로 make_handler를 호출해 업무별 함수를 만드세요.
    # builder에 name을 등록명으로 사용해 각 함수를 등록하고 END로 연결합니다.
    # 거절 안내를 담당하는 unsupported까지 모두 네 노드입니다.
    # BEGIN 20261231-A-03-05
    raise NotImplementedError("20261231-A-03-05")
    # END 20261231-A-03-05
    # TODO 20261231-A-03-06 · 허용 목록으로 조건부 간선 구성
    # classify 뒤에 choose 함수를 사용하는 조건부 간선을 추가하세요.
    # messages의 각 키를 같은 이름의 노드로 연결합니다. classify에서 출발하는 고정 간선은 두지 않습니다.
    # BEGIN 20261231-A-03-06
    raise NotImplementedError("20261231-A-03-06")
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

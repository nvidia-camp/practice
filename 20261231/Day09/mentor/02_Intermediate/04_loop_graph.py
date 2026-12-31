"""4교시 · Intermediate | 오류 유형, 업무 종류, 남은 시도 횟수로 다음 경로를 고릅니다. (교안 38~47쪽)

outcomes에는 시도별 모의 결과가 들어 있습니다.
첫 결과가 일시 오류여도 보고서 요청은 두 번째 항목을 읽지 않습니다.
"""
from operator import add
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph


MAX_ATTEMPTS = 2
Outcome = Literal["ok", "temporary", "permanent"]


class State(TypedDict):
    task: Literal["power", "report"]
    outcomes: list[Outcome]
    attempts: int
    status: Literal["pending", "ok", "temporary", "permanent"]
    answer: str
    trace: Annotated[list[str], add]


def read_outcome(outcomes: list[Outcome], index: int) -> Outcome:
    # 해설 20261231-I-04-01 · 모의 호출의 결과 결정하기
    # 파이썬에서 -1은 마지막 항목을 뜻한다. 0 이상인지도 확인해야 잘못된 인덱스를 마지막 결과로 오인하지 않는다.
    # 미리 정한 응답이 더 없으면 permanent를 반환한다. 목록 자체가 남아 있어 같은 실패를 다시 재현할 수 있다.
    # BEGIN 20261231-I-04-01
    if 0 <= index < len(outcomes):
        return outcomes[index]
    return "permanent"
    # END 20261231-I-04-01


def execute(state: State) -> dict:
    # 해설 20261231-I-04-02 · 모의 호출과 부분 갱신 연결하기
    # 호출 전 횟수를 인덱스로 넣고 시도한 뒤에 1을 더한다. 오류가 났어도 한 번 시도한 셈이다.
    # status는 마지막 값으로 교체된다. trace는 누적되므로 이번 방문인 execute 하나만 넘긴다.
    # BEGIN 20261231-I-04-02
    previous = state["attempts"]
    outcome = read_outcome(state["outcomes"], previous)
    return {"status": outcome, "attempts": previous + 1, "trace": ["execute"]}
    # END 20261231-I-04-02


def after_verify(state: State) -> Literal["retry", "finish"]:
    # 해설 20261231-I-04-03 · 재시도 허용 정책 구현하기
    # is_power는 업무 종류, is_temporary는 복구 가능성, can_retry는 남은 시도 기회를 나타낸다.
    # 첫 전력 일시 오류 뒤에는 세 값이 모두 참이다. 두 번째에는 can_retry가, 보고서 요청에는 is_power가 거짓이다.
    # BEGIN 20261231-I-04-03
    is_power = state["task"] == "power"
    is_temporary = state["status"] == "temporary"
    can_retry = state["attempts"] < MAX_ATTEMPTS
    if is_power and is_temporary and can_retry:
        return "retry"
    return "finish"
    # END 20261231-I-04-03


def finish(state: State) -> dict:
    # status는 마지막 모의 호출의 결과로 남겨 실패 원인을 확인합니다.
    answer = "성공" if state["status"] == "ok" else "실패"
    return {"answer": answer, "trace": ["finish"]}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("execute", execute)
    builder.add_node("finish", finish)
    builder.add_edge(START, "execute")
    # 해설 20261231-I-04-04 · 조건 간선으로 재시도와 정상 종료 연결
    # execute 뒤의 조건부 간선이 재시도와 종료 중 하나를 고른다. 고정 간선까지 연결하면 재실행 중에도 종료 노드가 실행될 수 있다.
    # 첫 실패 후 성공한 기록은 execute → execute → finish다. 마지막 응답은 finish 한 곳에서 만든다.
    # BEGIN 20261231-I-04-04
    builder.add_conditional_edges("execute", after_verify, {"retry": "execute", "finish": "finish"})
    builder.add_edge("finish", END)
    # END 20261231-I-04-04
    return builder.compile()


if __name__ == "__main__":
    graph = build_graph()
    cases = [
        ("power", ["ok"], 1, "ok", "성공"),
        ("power", ["temporary", "ok"], 2, "ok", "성공"),
        ("power", ["temporary", "temporary", "ok"], 2, "temporary", "실패"),
        ("power", ["permanent", "ok"], 1, "permanent", "실패"),
        ("report", ["temporary", "ok"], 1, "temporary", "실패"),
        ("power", ["temporary"], 2, "permanent", "실패"),
        ("power", ["temporary", "permanent"], 2, "permanent", "실패"),
    ]
    for task, outcomes, count, status, answer in cases:
        init = {"task": task, "outcomes": outcomes.copy(), "attempts": 0,
                "status": "pending", "answer": "", "trace": []}
        result = graph.invoke(init, config={"recursion_limit": 12})
        print(task, outcomes, "→", result["answer"], "| 마지막 상태", result["status"],
              "| 시도", result["attempts"], "|", result["trace"])
        assert result["outcomes"] == outcomes and result["status"] == status, outcomes
        assert result["answer"] == answer and result["attempts"] == count <= MAX_ATTEMPTS, outcomes
        assert result["trace"] == ["execute"] * count + ["finish"], outcomes
    print("모의 시나리오 7개 검증 완료")

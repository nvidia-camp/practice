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
    # TODO 20261231-I-04-01 · 모의 호출의 결과 결정하기
    # 호출 전까지의 시도 횟수 index로 outcomes에서 이번 결과를 찾으세요.
    # index가 0 이상이고 목록 길이보다 작을 때만 해당 항목을 반환합니다. 그 외에는 'permanent'입니다.
    # 원래 목록은 그대로 둡니다. ['temporary', 'ok']에서 index가 1이면 'ok'입니다.
    # BEGIN 20261231-I-04-01
    raise NotImplementedError("20261231-I-04-01")
    # END 20261231-I-04-01


def execute(state: State) -> dict:
    # TODO 20261231-I-04-02 · 모의 호출과 부분 갱신 연결하기
    # state의 outcomes와 현재 attempts를 순서대로 read_outcome에 넘기세요.
    # 반환할 딕셔너리에는 status에 이번 결과, attempts에 1을 더한 횟수, trace에 ['execute']를 넣습니다.
    # 첫 결과가 실패여도 attempts는 1입니다. 이전 trace는 다시 넣지 않습니다.
    # BEGIN 20261231-I-04-02
    raise NotImplementedError("20261231-I-04-02")
    # END 20261231-I-04-02


def after_verify(state: State) -> Literal["retry", "finish"]:
    # TODO 20261231-I-04-03 · 재시도 허용 정책 구현하기
    # task가 'power', status가 'temporary', attempts가 MAX_ATTEMPTS 미만일 때만 'retry'를 반환하세요.
    # 나머지는 'finish'입니다. 전력의 두 번째 일시 오류와 보고서의 첫 일시 오류도 종료합니다.
    # BEGIN 20261231-I-04-03
    raise NotImplementedError("20261231-I-04-03")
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
    # TODO 20261231-I-04-04 · 조건 간선으로 재시도와 정상 종료 연결
    # execute 다음 경로를 after_verify로 고르는 조건부 간선을 만드세요.
    # 'retry'는 'execute', 'finish'는 'finish'에 연결합니다. execute의 고정 간선은 없습니다.
    # finish에서 END로 연결하세요. 재시도 후 성공하면 execute → execute → finish 순서입니다.
    # BEGIN 20261231-I-04-04
    raise NotImplementedError("20261231-I-04-04")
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

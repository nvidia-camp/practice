"""4교시 · Basic | 일시적 전력 오류에만 한 번 더 시도합니다. (교안 38~47쪽)

outcomes는 모의 호출 결과를 순서대로 담은 목록입니다. 네트워크를 사용하지 않습니다.
status에는 마지막 호출 상태, answer에는 최종 성공 여부가 남습니다.
"""
from operator import add
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


# 첫 호출도 1회입니다. 두 번까지 시도하면 추가 호출 기회는 한 번입니다.
MAX_ATTEMPTS = 2


class State(TypedDict):
    task: str
    outcomes: list[str]
    attempts: int
    status: str
    answer: str
    trace: Annotated[list[str], add]


def execute(state: State) -> dict:
    # 해설 20261231-B-04-01 · 모의 호출 결과를 읽고 시도 횟수 갱신
    # attempts는 지금까지 끝난 호출 수다. 첫 시도 전에는 0이므로 outcomes[0]을 읽고 나서 1을 더한다.
    # 목록을 다 쓴 뒤에는 permanent로 종료한다. trace에는 이번 방문만 보내면 add가 앞선 기록에 붙인다.
    # BEGIN 20261231-B-04-01
    i = state["attempts"]
    outcomes = state["outcomes"]
    status = outcomes[i] if i < len(outcomes) else "permanent"
    return {"attempts": i + 1, "status": status, "trace": ["execute"]}
    # END 20261231-B-04-01


def next_step(state: State) -> str:
    # 해설 20261231-B-04-02 · 재시도할 수 있는 경우만 골라내기
    # 시도 상한 2회에는 첫 호출이 들어간다. 전력 업무에서 첫 시도가 일시 오류였을 때만 한 번 더 기회가 있다.
    # 이미 성공했거나 같은 입력으로 해결하기 어려운 오류면 끝낸다. 보고서 Agent는 자체적으로 호출 횟수를 관리한다.
    # BEGIN 20261231-B-04-02
    if (state["task"] == "power"
            and state["status"] == "temporary"
            and state["attempts"] < MAX_ATTEMPTS):
        return "retry"
    return "finish"
    # END 20261231-B-04-02


def finish(state: State) -> dict:
    # 마지막 상태를 그대로 남기면 실패가 일시 오류의 누적 때문인지 확인할 수 있습니다.
    answer = "성공" if state["status"] == "ok" else "실패"
    return {"answer": answer, "trace": ["finish"]}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("execute", execute)
    builder.add_node("finish", finish)
    builder.add_edge(START, "execute")
    # retry를 현재 노드로 연결하면 같은 함수를 갱신된 State로 다시 실행합니다.
    builder.add_conditional_edges("execute", next_step, {"retry": "execute", "finish": "finish"})
    builder.add_edge("finish", END)
    return builder.compile()


if __name__ == "__main__":
    graph = build_graph()
    # 두 번째 값이 있어도 첫 시도에서 종료되면 그 값은 사용되지 않습니다.
    cases = [
        ("power", ["ok"], 1, "성공"),
        ("power", ["temporary", "ok"], 2, "성공"),
        ("power", ["temporary", "temporary", "ok"], 2, "실패"),
        ("power", ["permanent", "ok"], 1, "실패"),
        ("report", ["temporary", "ok"], 1, "실패"),
    ]
    for task, outcomes, count, answer in cases:
        init = {"task": task, "outcomes": outcomes, "attempts": 0,
                "status": "pending", "answer": "", "trace": []}
        # recursion_limit은 그래프가 진행할 수 있는 단계의 상한입니다.
        result = graph.invoke(init, config={"recursion_limit": 12})
        print(task, outcomes, "→", result["answer"], "| 시도", result["attempts"], "|", result["trace"])
        assert result["attempts"] == count <= MAX_ATTEMPTS, outcomes
        assert result["status"] == outcomes[count - 1] and result["answer"] == answer, outcomes
        assert result["trace"] == ["execute"] * count + ["finish"], outcomes
    print("모의 시나리오 5개 완료 · 총 시도 횟수는 최대 2회입니다.")

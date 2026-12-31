"""4교시 · Advanced | 업무별 호출 횟수와 그래프 실행 단계 제한을 대조합니다. (교안 38~47쪽)

HTTP 응답은 (모의 상태 코드, 응답 형식 통과 여부) 쌍으로 재현합니다.
모든 실행에 업무 상한과 그래프 단계 제한을 함께 적용합니다. 외부 요청은 없습니다.
"""
from operator import add
from typing import Annotated, Literal, TypedDict

from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph


MAX_ATTEMPTS = 2
STEP_LIMIT = 12
Task = Literal["power", "report"]
Outcome = Literal["ok", "temporary", "permanent"]
MockResponse = tuple[int, bool]


class State(TypedDict):
    task: Task
    outcomes: list[MockResponse]
    attempts: int
    status: Literal["pending", "ok", "temporary", "permanent"]
    history: Annotated[list[Outcome], add]
    trace: Annotated[list[str], add]
    answer: str


def classify_response(response: MockResponse) -> Outcome:
    # 해설 20261231-A-04-01 · 모의 응답을 업무 상태로 변환하기
    # 200은 전송 결과이고 valid는 내용이 규격에 맞는지를 나타낸다. (200, False)는 같은 요청을 반복해도 고칠 수 없는 응답 오류로 본다.
    # 이 모의 실험에서는 서버가 일시적으로 응답하지 못한 503만 재시도 후보로 둔다.
    # BEGIN 20261231-A-04-01
    code, valid = response
    if code == 200 and valid:
        return "ok"
    if code == 503:
        return "temporary"
    return "permanent"
    # END 20261231-A-04-01


def execute(state: State) -> dict:
    # 해설 20261231-A-04-02 · 시도별 모의 응답 읽기
    # 첫 호출 전에는 attempts가 0이다. 이 값을 인덱스로 쓰면 첫 응답부터 하나씩 읽으면서 원래 목록을 보존할 수 있다.
    # 준비된 응답이 없으면 permanent로 끝낸다. 마지막 응답이 일시 오류였어도 그 값을 다시 읽지 않는다.
    # BEGIN 20261231-A-04-02
    i = state["attempts"]
    responses = state["outcomes"]
    outcome: Outcome = classify_response(responses[i]) if i < len(responses) else "permanent"
    # END 20261231-A-04-02
    # 해설 20261231-A-04-03 · 마지막 결과와 누적 이력을 분리해 반환
    # status에는 마지막 상태가 남고 history에는 시도별 상태가 누적된다. 첫 실패 뒤 성공하면 status는 ok이고 history에는 두 결과가 남는다.
    # history와 trace에는 add가 적용된다. 노드가 이번 값만 목록에 담아야 앞선 기록이 중복되지 않는다.
    # BEGIN 20261231-A-04-03
    return {"attempts": i + 1, "status": outcome, "history": [outcome], "trace": ["execute"]}
    # END 20261231-A-04-03


def after_verify(state: State) -> Literal["retry", "finish"]:
    # 해설 20261231-A-04-04 · 업무별 반복 상한 적용하기
    # 업무 상한 MAX_ATTEMPTS는 최초 호출도 센다. 전력 업무의 첫 일시 오류에서만 다시 시도하고 보고서 요청은 한 번에 끝낸다.
    # STEP_LIMIT은 그래프 실행 단계 제한이다. 노드를 몇 단계 거쳤는지와 도구를 몇 번 불렀는지는 별개다.
    # BEGIN 20261231-A-04-04
    if (state["task"] == "power"
            and state["status"] == "temporary"
            and state["attempts"] < MAX_ATTEMPTS):
        return "retry"
    return "finish"
    # END 20261231-A-04-04


def finish(state: State) -> dict:
    # 해설 20261231-A-04-05 · 종료 원인을 식별할 수 있는 응답 만들기
    # 성공과 영구 오류는 직전 상태만으로 종료 이유를 알 수 있다. 일시 오류라면 업무 종류까지 봐야 한다.
    # 보고서는 처음부터 반복을 허용하지 않고, 전력은 두 번째 실패로 기회를 소진했다. 같은 temporary라도 안내 문구가 달라진다.
    # BEGIN 20261231-A-04-05
    if state["status"] == "ok":
        answer = "성공"
    elif state["status"] == "permanent":
        answer = "영구 오류"
    elif state["task"] == "report":
        answer = "보고서 재시도 금지"
    else:
        answer = "시도 상한 도달"
    return {"answer": answer, "trace": ["finish"]}
    # END 20261231-A-04-05


def build_graph():
    builder = StateGraph(State)
    builder.add_node("execute", execute)
    builder.add_node("finish", finish)
    # 해설 20261231-A-04-06 · 재실행 경로와 종료 경로 조립
    # execute에서 after_verify가 다음 경로를 고른다. retry를 execute에 다시 연결하면 갱신된 횟수로 다음 결과를 읽는다.
    # finish는 최종 답변을 기록한 뒤 END로 이어진다. 첫 호출이 성공했더라도 이 단계는 한 번 거친다.
    # BEGIN 20261231-A-04-06
    builder.add_edge(START, "execute")
    builder.add_conditional_edges("execute", after_verify, {"retry": "execute", "finish": "finish"})
    builder.add_edge("finish", END)
    return builder.compile()
    # END 20261231-A-04-06


def initial(task: Task, responses: list[MockResponse]) -> State:
    # 요청마다 목록과 카운터를 새로 만들어 과거 요청의 기록이 섞이는 것을 방지합니다.
    return {"task": task, "outcomes": responses.copy(), "attempts": 0,
            "status": "pending", "history": [], "trace": [], "answer": ""}


def check_result(result: State, expected: list[Outcome], answer: str):
    count = result["attempts"]
    assert 1 <= count <= MAX_ATTEMPTS and count == len(expected), result
    assert result["history"] == expected, result
    assert result["status"] == expected[-1] and result["answer"] == answer, result
    # count와 별도로 실행 경로를 검사해야 카운터만 틀리게 올린 구현도 발견할 수 있습니다.
    assert result["trace"] == ["execute"] * count + ["finish"], result


def show_runtime_limit(graph, state: State):
    # 한 단계만 허용하면 execute 다음 단계까지 가기 전에 런타임이 실행을 중단합니다.
    # 업무의 호출 상한은 그대로 둔 채 recursion_limit만 바꿔도 이 예외가 발생합니다.
    try:
        graph.invoke(state, config={"recursion_limit": 1})
    except GraphRecursionError:
        return "단계 제한 감지"
    raise AssertionError("여러 단계가 필요한 시나리오에서 GraphRecursionError가 발생해야 합니다.")


if __name__ == "__main__":
    graph = build_graph()
    ok = (200, True)
    busy = (503, False)
    invalid = (422, False)
    malformed = (200, False)
    cases = [
        ("power", [ok], ["ok"], "성공"),
        ("power", [busy, ok], ["temporary", "ok"], "성공"),
        ("power", [busy, busy, ok], ["temporary", "temporary"], "시도 상한 도달"),
        ("power", [invalid, ok], ["permanent"], "영구 오류"),
        ("report", [busy, ok], ["temporary"], "보고서 재시도 금지"),
        ("power", [malformed, ok], ["permanent"], "영구 오류"),
        ("power", [busy], ["temporary", "permanent"], "영구 오류"),
        ("report", [ok], ["ok"], "성공"),
    ]
    for task, responses, expected, answer in cases:
        result = graph.invoke(initial(task, responses), config={"recursion_limit": STEP_LIMIT})
        print(task, responses, "→", result["answer"], "| 시도", result["attempts"],
              "|", result["history"], "|", result["trace"])
        assert result["outcomes"] == responses
        check_result(result, expected, answer)

    # 동일한 입력의 두 결과를 비교합니다. 업무 조건은 고정하고 런타임 설정만 바꿉니다.
    limit_result = show_runtime_limit(graph, initial("power", [busy, ok]))
    assert limit_result == "단계 제한 감지"
    print("recursion_limit=1 →", limit_result, "(의도된 GraphRecursionError)")
    result = graph.invoke(initial("power", [busy, ok]), config={"recursion_limit": STEP_LIMIT})
    check_result(result, ["temporary", "ok"], "성공")
    print(f"recursion_limit={STEP_LIMIT} →", result["trace"], "| 시도", result["attempts"])
    print("모의 시나리오 8개와 런타임 단계 제한 비교 완료")

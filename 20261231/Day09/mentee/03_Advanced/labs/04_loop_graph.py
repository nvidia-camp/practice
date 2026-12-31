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
    # TODO 20261231-A-04-01 · 모의 응답을 업무 상태로 변환하기
    # response를 상태 코드 code와 응답 형식 통과 여부 valid로 나누세요.
    # 200이고 valid가 참이면 'ok', 503이면 'temporary'를 반환합니다.
    # 422, (200, False)를 비롯한 나머지는 모두 'permanent'입니다.
    # BEGIN 20261231-A-04-01
    raise NotImplementedError("20261231-A-04-01")
    # END 20261231-A-04-01


def execute(state: State) -> dict:
    # TODO 20261231-A-04-02 · 시도별 모의 응답 읽기
    # 시도 전 state["attempts"]를 i에 저장한 뒤 state["outcomes"]에서 i번째 쌍을 읽으세요.
    # 해당 쌍이 있으면 classify_response 결과를, 없으면 'permanent'를 outcome에 담습니다. 원본은 유지합니다.
    # BEGIN 20261231-A-04-02
    raise NotImplementedError("20261231-A-04-02")
    # END 20261231-A-04-02
    # TODO 20261231-A-04-03 · 마지막 결과와 누적 이력을 분리해 반환
    # attempts에 i+1, status에 outcome을 담고 history에는 [outcome], trace에는 ['execute']를 담아 반환하세요.
    # 한 딕셔너리에 네 키를 넣습니다. 두 번째 실행 뒤에는 history 길이가 2이고 마지막 원소가 status와 같아야 합니다.
    # BEGIN 20261231-A-04-03
    raise NotImplementedError("20261231-A-04-03")
    # END 20261231-A-04-03


def after_verify(state: State) -> Literal["retry", "finish"]:
    # TODO 20261231-A-04-04 · 업무별 반복 상한 적용하기
    # task가 'power', status가 'temporary', attempts가 MAX_ATTEMPTS 미만일 때만 'retry'를 반환하세요.
    # 성공, 영구 오류, 기회 소진, 보고서 요청은 모두 'finish'입니다.
    # 최초 호출도 한 번으로 셉니다. 그래프 단계 제한 STEP_LIMIT은 여기서 쓰지 않습니다.
    # BEGIN 20261231-A-04-04
    raise NotImplementedError("20261231-A-04-04")
    # END 20261231-A-04-04


def finish(state: State) -> dict:
    # TODO 20261231-A-04-05 · 종료 원인을 식별할 수 있는 응답 만들기
    # status가 'ok'면 answer에 '성공', 'permanent'면 '영구 오류'를 담으세요.
    # 일시 오류 중 보고서 업무는 '보고서 재시도 금지', 전력 업무는 '시도 상한 도달'입니다.
    # answer와 trace 목록 ['finish']만 새 딕셔너리로 반환합니다. status와 attempts는 유지합니다.
    # BEGIN 20261231-A-04-05
    raise NotImplementedError("20261231-A-04-05")
    # END 20261231-A-04-05


def build_graph():
    builder = StateGraph(State)
    builder.add_node("execute", execute)
    builder.add_node("finish", finish)
    # TODO 20261231-A-04-06 · 재실행 경로와 종료 경로 조립
    # START를 execute에 연결하고 execute 뒤에서 after_verify로 다음 경로를 정하세요.
    # 'retry'는 execute로 돌아가고 'finish'는 finish 노드로 갑니다.
    # finish에서 END로 연결한 뒤 컴파일한 그래프를 반환합니다. 곧바로 성공해도 finish는 한 번 실행합니다.
    # BEGIN 20261231-A-04-06
    raise NotImplementedError("20261231-A-04-06")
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

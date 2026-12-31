"""1교시 Advanced | 사용자 요청과 검증 결과를 분리합니다. (교안 5~16쪽)

여기서는 문장이 필요한 report와 power 예시만 다룹니다.
5교시의 실제 전력 예측 입력에는 별도로 28일치 데이터가 필요합니다.
"""

from typing import TypedDict


class State(TypedDict):
    # 해설 20261231-A-01-01 · 검증 가능한 State 설계
    # task와 query는 요청 원문이다. clean에는 정리한 문장, error에는 검증 결과, answer에는 사용자에게 보낼 문구를 둔다.
    # 다섯 필드 모두 문자열이다. error가 비어 있으면 다음 단계에서 clean을 사용할 수 있다.
    # BEGIN 20261231-A-01-01
    task: str
    query: str
    clean: str
    error: str
    answer: str
    # END 20261231-A-01-01


def validate(task: object, query: object) -> str:
    # 해설 20261231-A-01-02 · 업무 허용 목록 검사
    # 목록 같은 값으로 집합의 원소인지 검사하면 TypeError가 난다. 문자열인지 먼저 보면 잘못된 자료형도 같은 오류 코드로 처리할 수 있다.
    # or의 앞 조건이 참이면 다음 검사를 건너뛴다. report와 power만 통과해 문장 검사로 넘어간다.
    # BEGIN 20261231-A-01-02
    if not isinstance(task, str) or task not in {"report", "power"}:
        return "unsupported_task"
    # END 20261231-A-01-02

    # 해설 20261231-A-01-03 · 문자열 자료형과 빈 요청 검사
    # None에 strip()을 호출하면 예외가 난다. 문자열인지 먼저 확인하면 자료형 오류와 내용이 없는 요청을 구분할 수 있다.
    # None은 invalid_type, 공백만 든 문자열은 empty_query, 유효한 문장은 빈 오류 코드를 반환한다.
    # BEGIN 20261231-A-01-03
    if not isinstance(query, str):
        return "invalid_type"
    if not query.strip():
        return "empty_query"
    return ""
    # END 20261231-A-01-03


def normalize(state: State) -> dict:
    # 해설 20261231-A-01-04 · 검증 결과에 따라 정제 값 갱신
    # validate가 오류를 돌려주면 clean을 비운다. 내용이 있어도 지원하지 않는 업무라면 다음 단계에서 그 문장을 처리하지 않는다.
    # error와 clean만 갱신하므로 실패한 입력도 원래의 task와 query를 확인할 수 있다.
    # BEGIN 20261231-A-01-04
    error = validate(state["task"], state["query"])
    clean = "" if error else state["query"].strip()
    return {"error": error, "clean": clean}
    # END 20261231-A-01-04


def answer(state: State) -> dict:
    # 해설 20261231-A-01-05 · 결과에 맞는 응답 구성
    # 먼저 error를 확인해야 검증에서 거절된 요청에 접수 문구를 보내지 않는다.
    # 유효한 요청은 task와 clean으로 "[report] 접수: 보고서 조회"처럼 표시한다. answer 외의 필드는 그대로 남는다.
    # BEGIN 20261231-A-01-05
    if state["error"]:
        return {"answer": "입력 오류: " + state["error"]}
    return {"answer": f'[{state["task"]}] 접수: {state["clean"]}'}
    # END 20261231-A-01-05


def run(task: str, query: str, expected_error: str) -> None:
    original: State = {"task": task, "query": query, "clean": "", "error": "", "answer": ""}
    before = original.copy()
    # 해설 20261231-A-01-06 · 부분 갱신 적용과 원문 보존
    # 정리 결과를 반영한 prepared를 넘겨야 answer가 최신 clean과 error를 읽는다. 두 번 모두 변경값을 오른쪽에 놓는다.
    # 각 단계에서 새 딕셔너리를 만들면 original이 바뀌었는지 before와 대조하고 중간 결과도 별도로 살필 수 있다.
    # BEGIN 20261231-A-01-06
    update = normalize(original)
    prepared = {**original, **update}
    reply = answer(prepared)
    final = {**prepared, **reply}
    # END 20261231-A-01-06

    print("입력", before, "→ 갱신", update, reply, "→ 최종", final)
    expected_clean = "" if expected_error else query.strip()
    expected_answer = ("입력 오류: " + expected_error if expected_error
                       else f"[{task}] 접수: {expected_clean}")
    assert original == before
    assert update == {"clean": expected_clean, "error": expected_error}
    assert prepared == {**before, **update}
    assert reply == {"answer": expected_answer}
    assert final == {**before, **update, **reply}


if __name__ == "__main__":
    assert State.__annotations__ == dict.fromkeys(("task", "query", "clean", "error", "answer"), str)
    run("report", "  보고서 조회 ", "")
    run("power", " 전력 예측 ", "")
    run("power", "   ", "empty_query")
    run("weather", "오늘 날씨", "unsupported_task")
    # 정상적인 문자열 입력만 실행하면 발견하기 어려운 두 실패 경로를 검사합니다.
    assert validate("report", None) == "invalid_type"
    assert validate([], "전력 예측") == "unsupported_task"
    print("[PASS] 정상 요청, 빈 문장, 미지원 업무, 잘못된 자료형")

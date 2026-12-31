"""1교시 Advanced | 사용자 요청과 검증 결과를 분리합니다. (교안 5~16쪽)

여기서는 문장이 필요한 report와 power 예시만 다룹니다.
5교시의 실제 전력 예측 입력에는 별도로 28일치 데이터가 필요합니다.
"""

from typing import TypedDict


class State(TypedDict):
    # TODO 20261231-A-01-01 · 검증 가능한 State 설계
    # task, query, clean, error, answer 다섯 필드를 str로 선언하세요.
    # task는 업무, query는 원문, clean은 정리한 문장, answer는 최종 응답입니다.
    # error에는 검증 오류 코드를 담습니다. 오류가 없을 때는 빈 문자열입니다.
    # BEGIN 20261231-A-01-01
    raise NotImplementedError("20261231-A-01-01")
    # END 20261231-A-01-01


def validate(task: object, query: object) -> str:
    # TODO 20261231-A-01-02 · 업무 허용 목록 검사
    # task가 문자열이고 정확히 "report" 또는 "power"인지 검사하세요.
    # 조건에 맞지 않으면 즉시 "unsupported_task"를 반환합니다. 목록이 들어와도 예외가 나면 안 됩니다.
    # 허용된 업무면 아래 문장 검사로 넘어갑니다.
    # BEGIN 20261231-A-01-02
    raise NotImplementedError("20261231-A-01-02")
    # END 20261231-A-01-02

    # TODO 20261231-A-01-03 · 문자열 자료형과 빈 요청 검사
    # query가 문자열이 아니면 "invalid_type", 양끝 공백을 제거한 뒤 비어 있으면 "empty_query"를 반환하세요.
    # 유효한 요청은 빈 문자열을 반환합니다. None처럼 strip()을 호출할 수 없는 값도 처리해야 합니다.
    # BEGIN 20261231-A-01-03
    raise NotImplementedError("20261231-A-01-03")
    # END 20261231-A-01-03


def normalize(state: State) -> dict:
    # TODO 20261231-A-01-04 · 검증 결과에 따라 정제 값 갱신
    # state의 task와 query를 순서대로 validate에 넘겨 오류 코드를 받으세요.
    # 오류가 있으면 clean을 비우고, 없으면 원문 양끝 공백을 지운 값을 담습니다.
    # 원본을 유지하고 error와 clean만 새 딕셔너리로 반환합니다.
    # BEGIN 20261231-A-01-04
    raise NotImplementedError("20261231-A-01-04")
    # END 20261231-A-01-04


def answer(state: State) -> dict:
    # TODO 20261231-A-01-05 · 결과에 맞는 응답 구성
    # 오류가 있으면 "입력 오류: " 뒤에 error를 붙이세요. 정상이면 task와 clean으로 "[업무] 접수: 정제문"을 만듭니다.
    # answer 키만 담은 딕셔너리를 반환합니다. 보고서 응답 예시는 "[report] 접수: 보고서 조회"입니다.
    # BEGIN 20261231-A-01-05
    raise NotImplementedError("20261231-A-01-05")
    # END 20261231-A-01-05


def run(task: str, query: str, expected_error: str) -> None:
    original: State = {"task": task, "query": query, "clean": "", "error": "", "answer": ""}
    before = original.copy()
    # TODO 20261231-A-01-06 · 부분 갱신 적용과 원문 보존
    # normalize(original)의 결과를 update에, original에 update를 반영한 결과를 prepared에 담으세요.
    # answer(prepared)의 결과를 reply에, prepared에 reply를 반영한 결과를 final에 저장합니다.
    # 두 번 모두 {**원본, **변경값} 순서로 새 딕셔너리를 만듭니다. original과 prepared는 보존합니다.
    # BEGIN 20261231-A-01-06
    raise NotImplementedError("20261231-A-01-06")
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

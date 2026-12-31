"""1교시 Intermediate | 원문을 보존하며 공백 정리와 응답 생성을 분리합니다. (교안 5~16쪽)"""

from typing import TypedDict


class State(TypedDict):
    # TODO 20261231-I-01-01 · 세 가지 상태 필드 선언
    # State에 원문 query, 정리한 문장 clean, 응답 answer를 str로 선언하세요.
    # 문자열 필드는 title: str처럼 씁니다. 초기값은 run()에서 채웁니다.
    # BEGIN 20261231-I-01-01
    raise NotImplementedError("20261231-I-01-01")
    # END 20261231-I-01-01


def normalize(state: State) -> dict:
    # TODO 20261231-I-01-02 · 원문 양끝의 공백 제거
    # state의 query에 strip()을 적용하고 clean 키만 담은 새 딕셔너리를 반환하세요.
    # 원문과 단어 사이의 공백은 유지합니다. " 전력  예측 "의 clean은 "전력  예측"입니다.
    # BEGIN 20261231-I-01-02
    raise NotImplementedError("20261231-I-01-02")
    # END 20261231-I-01-02


def answer(state: State) -> dict:
    # TODO 20261231-I-01-03 · 정리된 요청으로 응답 생성
    # "접수: " 뒤에 clean의 문장을 붙여 answer 키만 담은 딕셔너리를 반환하세요.
    # clean이 "전력 예측"이면 응답은 "접수: 전력 예측"입니다.
    # BEGIN 20261231-I-01-03
    raise NotImplementedError("20261231-I-01-03")
    # END 20261231-I-01-03


def run(text: str) -> None:
    initial: State = {"query": text, "clean": "", "answer": ""}
    update = normalize(initial)
    # TODO 20261231-I-01-04 · 두 번의 부분 갱신을 순서대로 적용
    # initial과 update를 합친 새 딕셔너리를 cleaned에 저장하세요.
    # answer(cleaned)의 결과를 reply에, cleaned와 reply를 합친 결과를 final에 담습니다.
    # {**왼쪽, **오른쪽}에서 같은 키는 오른쪽 값이 남습니다. query는 원문과 공백까지 같아야 합니다.
    # BEGIN 20261231-I-01-04
    raise NotImplementedError("20261231-I-01-04")
    # END 20261231-I-01-04

    print("초기 상태", initial)
    print("normalize 반환", update, "→ 중간 상태", cleaned)
    print("answer 반환", reply, "→ 최종 상태", final)
    assert State.__annotations__ == {"query": str, "clean": str, "answer": str}
    assert initial == {"query": text, "clean": "", "answer": ""}
    assert update == {"clean": text.strip()}
    assert cleaned == {**initial, "clean": text.strip()}
    assert reply == {"answer": "접수: " + text.strip()}
    assert final == {"query": text, "clean": text.strip(), "answer": reply["answer"]}


if __name__ == "__main__":
    run("  보고서 조회 ")
    run(" 전력  예측  ")
    print("[PASS] 원문 유지, 양끝 공백 제거, 응답 생성")

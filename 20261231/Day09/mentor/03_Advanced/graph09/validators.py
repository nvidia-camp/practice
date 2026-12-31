"""5교시 · Advanced | 상태를 변경하거나 네트워크를 호출하지 않고 입력과 업무 응답을 확인합니다."""
from datetime import date, timedelta
from math import isfinite


def finite_number(value) -> bool:
    # bool은 int의 하위 타입입니다. 타입을 정확히 비교해 전력값으로 True가 들어오는 것을 막습니다.
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


def valid_days(days) -> bool:
    """마지막 측정일의 다음 날까지 날짜로 표현할 수 있어야 합니다."""
    if not isinstance(days, list) or len(days) != 28:
        return False
    dates = []
    for item in days:
        if not isinstance(item, dict) or set(item) != {"date", "gwh"}:
            return False
        if not finite_number(item["gwh"]) or not 0 < item["gwh"] <= 100000:
            return False
        try:
            parsed = date.fromisoformat(item["date"])
        except (TypeError, ValueError):
            return False
        # compact ISO 형식(예: 20200101)까지 허용하지 않도록 원문과 대조합니다.
        if parsed.isoformat() != item["date"]:
            return False
        dates.append(parsed)
    # 정렬로 입력을 바꾸지 않습니다. 역순·중복·누락은 각각 잘못된 입력으로 판정합니다.
    return dates[-1] != date.max and all(
        b - a == timedelta(days=1) for a, b in zip(dates, dates[1:])
    )


def valid_report(result) -> bool:
    # 응답 형식과 업무 성공 여부를 별개로 판정합니다. 근거 부족도 허용되는 응답 형식입니다.
    return (
        isinstance(result, dict)
        and result.get("status") in ("completed", "insufficient_evidence", "incomplete")
        and isinstance(result.get("answer"), str) and bool(result["answer"].strip())
        and isinstance(result.get("sources"), list)
        and isinstance(result.get("tool_trace"), list)
    )


def valid_power(result, days: list[dict]) -> bool:
    """days는 valid_days를 통과한 요청입니다."""
    # 해설 20261231-A-05-03 · 전력 모델 응답 검증하기
    # days는 입력 검사를 통과한 목록이다. 마지막 날에 하루를 더하면 월말과 연말에도 예측 대상일을 정확히 구할 수 있다.
    # 응답의 업무, 날짜, 단위, 모델명과 유한한 수치인지 함께 검사한다. 모델이 바뀌어도 특정 예측값에 의존하지 않는다.
    # BEGIN 20261231-A-05-03
    expected = date.fromisoformat(days[-1]["date"]) + timedelta(days=1)
    return (
        isinstance(result, dict)
        and result.get("task") == "power"
        and result.get("date") == expected.isoformat()
        and result.get("unit") == "GWh"
        and isinstance(result.get("model"), str) and bool(result["model"].strip())
        and finite_number(result.get("value"))
    )
    # END 20261231-A-05-03

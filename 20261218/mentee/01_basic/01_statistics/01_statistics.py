"""1교시 · 검색 API 응답 시간을 요약하고 지연 기준을 검토합니다. 강의 6~24쪽."""

import json
import sys
from pathlib import Path
from statistics import mean, median, stdev

# 실측 로그 대신 수업용 응답 시간 9건을 사용합니다. 단위는 밀리초(ms)입니다.
SAMPLE = [180, 190, 190, 200, 200, 210, 210, 220, 900]
LIMIT = 300
OUTPUT = Path(__file__).resolve().parent / "outputs" / "statistics.json"


def center(values):
    """숫자 두 개 이상을 받아 (평균, 중앙값, 표본 표준편차)를 돌려줍니다."""
    # TODO 20261218-B-01-01 · 평균·중앙값·표본 표준편차 계산하기 [필수]
    # 1. 맨 위에서 가져온 statistics의 세 함수를 사용하세요. 각 함수에는 숫자 목록 values를 전달합니다.
    # 2. 평균은 모든 값의 크기, 중앙값은 정렬했을 때 가운데 위치를 반영합니다. 퍼짐은 분모에 n−1을 쓰는 표본 표준편차로 구하세요.
    # 3. 결과 세 개를 위 순서의 튜플로 반환하세요. 함수 안에서 출력하거나 반올림하지 마세요.
    # 확인 · 입력이 [2, 4, 6]이면 세 값은 차례로 4, 4, 2입니다.
    # BEGIN 20261218-B-01-01
    raise NotImplementedError("20261218-B-01-01 · 평균·중앙값·표본 표준편차 계산하기")
    # END 20261218-B-01-01


def delay(values, limit):
    """(기준 초과 건수, 기준 초과 백분율)을 반환합니다."""
    # TODO 20261218-B-01-02 · 기준을 넘긴 건수와 백분율 구하기 [필수]
    # 1. values의 각 값이 limit보다 큰지 확인하고 그 건수를 세세요. 기준과 같은 값은 제외합니다.
    # 2. 초과 건수를 전체 건수로 나누고 100을 곱해 백분율을 구하세요. 분모는 입력 목록의 길이입니다.
    # 3. 건수와 백분율을 순서대로 묶어 반환하세요. 문자열이나 % 기호를 넣지 마세요.
    # 확인 · [100, 210, 210, 220]에 기준 210을 적용하면 1건, 25%입니다.
    # BEGIN 20261218-B-01-02
    raise NotImplementedError("20261218-B-01-02 · 기준을 넘긴 건수와 백분율 구하기")
    # END 20261218-B-01-02


def summarize(values, limit):
    """통계량과 기준을 한 묶음으로 저장해 세 조건을 비교합니다."""
    avg, middle, spread = center(values)
    slow, pct = delay(values, limit)
    return {
        "n": len(values),
        "mean_ms": avg,
        "median_ms": middle,
        "stdev_ms": spread,
        "limit_ms": limit,
        "slow_count": slow,
        "slow_pct": pct,
    }


def scenarios(values, limit, replacement, other_limit):
    """입력 목록을 보존하고 세 조건의 요약 결과를 하나의 사전에 담습니다."""
    # TODO 20261218-B-01-03 · 측정값과 기준을 독립적으로 변경하기 [필수]
    # 1. 아래 세 가지 조건마다 summarize(값 목록, 기준)를 한 번씩 호출해 그 결과를 지정된 키에 넣고 사전을 반환하세요.
    # 2. baseline에는 원래 values와 원래 limit을 사용합니다.
    # 3. changed_value에는 마지막 값만 replacement로 바꾼 새 목록과 원래 limit을 사용합니다. values 자체를 수정하지 마세요.
    # 4. changed_limit에는 원래 values와 새 기준 other_limit을 사용합니다. 앞 단계에서 바꾼 목록을 재사용하면 두 조건이 섞입니다.
    # 확인 · 수업 예시의 changed_limit에는 900 ms가 다시 포함되고 210 ms는 초과 건수에서 빠집니다.
    # BEGIN 20261218-B-01-03
    raise NotImplementedError("20261218-B-01-03 · 측정값과 기준을 독립적으로 변경하기")
    # END 20261218-B-01-03


def analyze():
    result = scenarios(SAMPLE, LIMIT, replacement=230, other_limit=210)
    return result


def main(output=OUTPUT):
    result = analyze()
    for key, label in (
        ("baseline", "원래 표본"),
        ("changed_value", "900 → 230 ms"),
        ("changed_limit", "기준 300 → 210 ms"),
    ):
        r = result[key]
        print(f"{label} · {r['n']}건")
        print(f"  평균 {r['mean_ms']:.2f} ms, 중앙값 {r['median_ms']:g} ms, "
              f"표본 표준편차 {r['stdev_ms']:.2f} ms")
        print(f"  {r['limit_ms']} ms 초과 {r['slow_count']}/{r['n']}건 ({r['slow_pct']:.2f}%)")

    # 화면에서만 반올림합니다. 파일에는 재계산할 수 있도록 원래 정밀도를 유지합니다.
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("저장 위치", output)
    print("reports/statistics_report.md에 결과와 해석을 기록하세요.")


if __name__ == "__main__":
    # VS Code에서 파일을 직접 실행해도 난이도 폴더의 공통 점검 모듈을 찾습니다.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common.progress import require

    require("20261218-B-01-01", "20261218-B-01-02", "20261218-B-01-03")
    main()

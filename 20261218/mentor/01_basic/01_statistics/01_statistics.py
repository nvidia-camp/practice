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
    # 해설 20261218-B-01-01 · 평균·중앙값·표본 표준편차 계산하기 [필수]
    # 1. mean은 합계를 표본 수로 나눕니다. 900 ms처럼 큰 값 하나도 평균에 영향을 줍니다.
    # 2. median은 순서상 가운데 값입니다. 건수가 짝수이면 가운데 두 값의 평균을 구합니다.
    # 3. stdev는 편차 제곱의 합을 n−1로 나눈 뒤 제곱근을 취합니다. 표본이 두 건 이상 필요합니다.
    # 4. 세 값을 묶어 돌려주면 summarize에서 각각에 이름을 붙일 수 있습니다. 반올림은 표시할 때만 합니다.
    # BEGIN 20261218-B-01-01
    return mean(values), median(values), stdev(values)
    # END 20261218-B-01-01


def delay(values, limit):
    """(기준 초과 건수, 기준 초과 백분율)을 반환합니다."""
    # 해설 20261218-B-01-02 · 기준을 넘긴 건수와 백분율 구하기 [필수]
    # 1. 비교 결과 True는 1, False는 0으로 더할 수 있습니다. 합계가 기준을 넘긴 요청 수입니다.
    # 2. limit은 '초과' 기준입니다. 210 ms가 두 번 있어도 기준이 210 ms이면 두 건 모두 제외합니다.
    # 3. 분모는 현재 입력의 길이입니다. 결과에 100을 곱하므로 25%를 숫자 25로 돌려줍니다.
    # BEGIN 20261218-B-01-02
    slow = sum(x > limit for x in values)
    return slow, slow / len(values) * 100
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
    # 해설 20261218-B-01-03 · 측정값과 기준을 독립적으로 변경하기 [필수]
    # 1. 한 번에 한 가지 조건만 바꿔야 어느 변경이 결과 차이를 만들었는지 설명할 수 있습니다.
    # 2. copy로 별도의 목록을 만들고 인덱스 −1의 값만 교체합니다. 원래 표본은 이후 기준 변경 실험에도 필요합니다.
    # 3. changed_value의 기준은 원래 limit이고 changed_limit의 값 목록은 원래 values입니다. 반복 계산은 summarize에 맡깁니다.
    # BEGIN 20261218-B-01-03
    edited = values.copy()
    edited[-1] = replacement
    return {
        "baseline": summarize(values, limit),
        "changed_value": summarize(edited, limit),
        "changed_limit": summarize(values, other_limit),
    }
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

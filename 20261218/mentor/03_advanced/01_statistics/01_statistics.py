"""1교시 · 검색 API 응답 시간을 요약하고 지연 기준을 검토합니다. 강의 6~24쪽."""

import json
import sys
from math import comb
from pathlib import Path
from statistics import mean, median, stdev

# 실측 로그 대신 수업용 응답 시간 9건을 사용합니다. 단위는 밀리초(ms)입니다.
SAMPLE = [180, 190, 190, 200, 200, 210, 210, 220, 900]
LIMIT = 300
OUTPUT = Path(__file__).resolve().parent / "outputs" / "statistics.json"


def split_missing(records):
    """None을 제외한 목록과 None만 0으로 대체한 목록을 순서대로 반환합니다."""
    # 1. Python의 None은 여기서 R의 NA에 대응하는 미측정 표시입니다. 숫자 0도 조건식에서는 거짓이므로 if x로 거르면 안 됩니다.
    # 2. 첫 목록은 None만 제외합니다. 두 번째 목록은 같은 자리에 0을 채워 분모와 평균이 어떻게 달라지는지 보여 줍니다.
    # 3. 원자료를 보존하려고 새 목록 두 개를 생성합니다. 0 대체는 왜곡을 확인하기 위한 비교 실험입니다.
    observed = [x for x in records if x is not None]
    filled = [0 if x is None else x for x in records]
    return observed, filled


def summarize(values, limit):
    """측정된 값 두 개 이상을 받아 응답 시간 요약 사전을 만듭니다."""
    # 해설 20261218-A-01-01 · 유효 건수 기준으로 통계량과 초과율 계산하기 [필수]
    # 1. 유효한 관측만 남긴 목록의 크기 n을 분모로 씁니다. 실제로 측정한 0 ms도 한 건에 포함합니다.
    # 2. x > limit의 참을 합해 초과 건수를 구합니다. >=를 쓰면 기준과 같은 요청까지 포함됩니다.
    # 3. mean과 median으로 큰 값의 영향을 비교하고, stdev로 표본의 산포를 ms 단위로 계산합니다. stdev는 n−1을 사용합니다.
    # 4. 사전에 한계값과 초과 건수를 같이 기록해 같은 조건으로 다시 계산할 수 있도록 합니다. slow_pct의 단위는 %입니다.
    # BEGIN 20261218-A-01-01
    n = len(values)
    slow = sum(x > limit for x in values)
    return {
        "n": n,
        "mean_ms": mean(values),
        "median_ms": median(values),
        "stdev_ms": stdev(values),
        "limit_ms": limit,
        "slow_count": slow,
        "slow_pct": slow / n * 100,
    }
    # END 20261218-A-01-01


def scenarios(values, limit, replacement, other_limit):
    """입력 목록을 보존하고 세 조건의 요약 결과를 하나의 사전에 담습니다."""
    # 해설 20261218-A-01-02 · 측정값과 기준을 독립적으로 변경하기 [필수]
    # 1. 한 번에 한 가지 조건만 바꿔야 어느 변경이 결과 차이를 만들었는지 설명할 수 있습니다.
    # 2. copy로 별도의 목록을 만들고 인덱스 −1의 값만 교체합니다. 원래 표본은 이후 기준 변경 실험에도 필요합니다.
    # 3. changed_value의 기준은 원래 limit이고 changed_limit의 값 목록은 원래 values입니다. 반복 계산은 summarize에 맡깁니다.
    # BEGIN 20261218-A-01-02
    edited = values.copy()
    edited[-1] = replacement
    return {
        "baseline": summarize(values, limit),
        "changed_value": summarize(edited, limit),
        "changed_limit": summarize(values, other_limit),
    }
    # END 20261218-A-01-02


def upper_tail(n, p0, k):
    """독립인 n건의 초과 확률이 모두 p0일 때 k건 이상 초과할 확률을 구합니다."""
    # 해설 20261218-A-01-03 · 이항분포로 단측 검정의 p값 계산하기 [필수]
    # 1. 귀무가설의 초과 확률은 p0입니다. 같은 확률을 갖는 서로 독립인 요청을 가정해 이항분포를 적용합니다.
    # 2. comb(n, i)는 초과가 발생할 i개 위치를 고르는 경우의 수입니다. 각 배치의 확률은 초과 i건과 나머지 n−i건의 확률을 곱합니다.
    # 3. 관측한 k건과 그보다 많은 경우를 모두 더합니다. range의 상한은 제외되므로 n+1을 넣어 전부 초과한 경우도 포함합니다.
    # 4. p값은 귀무가설을 가정했을 때 이런 결과가 얼마나 드문지 알려 줍니다. 목표 달성 확률로 해석할 수 없습니다.
    # BEGIN 20261218-A-01-03
    probability = 0.0
    for i in range(k, n + 1):
        probability += comb(n, i) * p0 ** i * (1 - p0) ** (n - i)
    return probability
    # END 20261218-A-01-03


def missing_effect(records):
    """미측정 1건을 추가한 별도 예시입니다. 원래 표본의 900 ms는 관측값입니다."""
    observed, filled = split_missing(records)
    return {
        "total": len(records),
        "valid": len(observed),
        "missing_count": len(records) - len(observed),
        "excluded_mean_ms": mean(observed),
        "zero_filled_mean_ms": mean(filled),
        "excluded_median_ms": median(observed),
        "zero_filled_median_ms": median(filled),
    }


def analyze():
    result = scenarios(SAMPLE, LIMIT, replacement=230, other_limit=210)
    result["missing"] = missing_effect(SAMPLE + [None])
    # 관측 건수 1은 실제 예시, 2와 3은 지연이 더 많았다고 가정한 비교입니다.
    n = len(SAMPLE)
    p0 = 0.05
    result["binomial"] = {
        "n": n,
        "p0": p0,
        "upper_tail": {str(k): upper_tail(n, p0, k) for k in (1, 2, 3)},
    }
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
    m = result["missing"]
    print(f"미측정 추가 · 총 {m['total']}건 중 유효 {m['valid']}건, 결측 {m['missing_count']}건")
    print(f"  결측 제외 평균 {m['excluded_mean_ms']:.2f} ms, 0 대체 평균 {m['zero_filled_mean_ms']:.2f} ms")
    for k, p in result["binomial"]["upper_tail"].items():
        print(f"기준 초과 {k}건 이상 · 단측 p값 {p:.4f}")

    # 화면에서만 반올림합니다. 파일에는 재계산할 수 있도록 원래 정밀도를 유지합니다.
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("저장 위치", output)
    print("reports/statistics_report.md에 결과와 해석을 기록하세요.")


if __name__ == "__main__":
    # VS Code에서 파일을 직접 실행해도 난이도 폴더의 공통 점검 모듈을 찾습니다.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common.progress import require

    require("20261218-A-01-01", "20261218-A-01-02", "20261218-A-01-03")
    main()

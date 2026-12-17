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
    # TODO 20261218-A-01-01 · 유효 건수 기준으로 통계량과 초과율 계산하기 [필수]
    # 1. values에는 이미 유효한 값만 남았습니다. 건수를 세고 mean, median, stdev로 평균·중앙값·표본 표준편차를 구하세요.
    # 2. limit과 정확히 같은 값은 초과 건수에서 제외하세요. 초과율은 유효 건수를 분모로 삼아 0~100 사이의 숫자로 표현하세요.
    # 3. 사전 키는 n, mean_ms, median_ms, stdev_ms, limit_ms, slow_count, slow_pct입니다. 키마다 위 통계량과 기준을 숫자로 담아 반환하세요.
    # 확인 · [0, 2, 4, 6]에서 기준이 4면 유효 4건, 초과 1건, 초과율 25%입니다. 반올림은 출력부에서 합니다.
    # BEGIN 20261218-A-01-01
    raise NotImplementedError("20261218-A-01-01 · 유효 건수 기준으로 통계량과 초과율 계산하기")
    # END 20261218-A-01-01


def scenarios(values, limit, replacement, other_limit):
    """입력 목록을 보존하고 세 조건의 요약 결과를 하나의 사전에 담습니다."""
    # TODO 20261218-A-01-02 · 측정값과 기준을 독립적으로 변경하기 [필수]
    # 1. 아래 세 가지 조건마다 summarize(값 목록, 기준)를 한 번씩 호출해 그 결과를 지정된 키에 넣고 사전을 반환하세요.
    # 2. baseline에는 원래 values와 원래 limit을 사용합니다.
    # 3. changed_value에는 마지막 값만 replacement로 바꾼 새 목록과 원래 limit을 사용합니다. values 자체를 수정하지 마세요.
    # 4. changed_limit에는 원래 values와 새 기준 other_limit을 사용합니다. 앞 단계에서 바꾼 목록을 재사용하면 두 조건이 섞입니다.
    # 확인 · 수업 예시의 changed_limit에는 900 ms가 다시 포함되고 210 ms는 초과 건수에서 빠집니다.
    # BEGIN 20261218-A-01-02
    raise NotImplementedError("20261218-A-01-02 · 측정값과 기준을 독립적으로 변경하기")
    # END 20261218-A-01-02


def upper_tail(n, p0, k):
    """독립인 n건의 초과 확률이 모두 p0일 때 k건 이상 초과할 확률을 구합니다."""
    # TODO 20261218-A-01-03 · 이항분포로 단측 검정의 p값 계산하기 [필수]
    # 1. n은 시행 수, p0는 기준 초과 확률(0~1), k는 관측한 초과 건수입니다. 입력은 0 ≤ k ≤ n을 만족합니다.
    # 2. 초과 횟수 i를 k부터 n까지 바꾸며 정확히 i건이 초과할 확률을 합하세요. 마지막 n도 포함합니다.
    # 3. 한 항은 조합 수 comb(n, i)에 p0의 i제곱과 (1−p0)의 (n−i)제곱을 곱한 값입니다.
    # 4. 백분율로 변환하거나 반올림하지 말고 0에서 1 사이의 확률을 숫자로 반환하세요. n=2, p0=0.5, k=1이면 0.75입니다.
    # BEGIN 20261218-A-01-03
    raise NotImplementedError("20261218-A-01-03 · 이항분포로 단측 검정의 p값 계산하기")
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

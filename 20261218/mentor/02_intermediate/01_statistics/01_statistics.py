"""1교시 · 검색 API 응답 시간을 요약하고 지연 기준을 검토합니다. 강의 6~24쪽."""

import json
import sys
from pathlib import Path
from statistics import mean, median, stdev

# 실측 로그 대신 수업용 응답 시간 9건을 사용합니다. 단위는 밀리초(ms)입니다.
SAMPLE = [180, 190, 190, 200, 200, 210, 210, 220, 900]
LIMIT = 300
OUTPUT = Path(__file__).resolve().parent / "outputs" / "statistics.json"


def split_missing(records):
    """None을 제외한 목록과 None만 0으로 대체한 목록을 순서대로 반환합니다."""
    # 해설 20261218-I-01-01 · 미측정과 실제 0 ms를 구분하기 [필수]
    # 1. Python의 None은 여기서 R의 NA에 대응하는 미측정 표시입니다. 숫자 0도 조건식에서는 거짓이므로 if x로 거르면 안 됩니다.
    # 2. 첫 목록은 None만 제외합니다. 두 번째 목록은 같은 자리에 0을 채워 분모와 평균이 어떻게 달라지는지 보여 줍니다.
    # 3. 원자료를 보존하려고 새 목록 두 개를 생성합니다. 0 대체는 왜곡을 확인하기 위한 비교 실험입니다.
    # BEGIN 20261218-I-01-01
    observed = [x for x in records if x is not None]
    filled = [0 if x is None else x for x in records]
    return observed, filled
    # END 20261218-I-01-01


def summarize(values, limit):
    """측정된 값 두 개 이상을 받아 응답 시간 요약 사전을 만듭니다."""
    # 해설 20261218-I-01-02 · 유효 건수 기준으로 통계량과 초과율 계산하기 [필수]
    # 1. 유효한 관측만 남긴 목록의 크기 n을 분모로 씁니다. 실제로 측정한 0 ms도 한 건에 포함합니다.
    # 2. x > limit의 참을 합해 초과 건수를 구합니다. >=를 쓰면 기준과 같은 요청까지 포함됩니다.
    # 3. mean과 median으로 큰 값의 영향을 비교하고, stdev로 표본의 산포를 ms 단위로 계산합니다. stdev는 n−1을 사용합니다.
    # 4. 사전에 한계값과 초과 건수를 같이 기록해 같은 조건으로 다시 계산할 수 있도록 합니다. slow_pct의 단위는 %입니다.
    # BEGIN 20261218-I-01-02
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
    # END 20261218-I-01-02


def scenarios(values, limit, replacement, other_limit):
    """입력 목록을 보존하고 세 조건의 요약 결과를 하나의 사전에 담습니다."""
    # 해설 20261218-I-01-03 · 측정값과 기준을 독립적으로 변경하기 [필수]
    # 1. 한 번에 한 가지 조건만 바꿔야 어느 변경이 결과 차이를 만들었는지 설명할 수 있습니다.
    # 2. copy로 별도의 목록을 만들고 인덱스 −1의 값만 교체합니다. 원래 표본은 이후 기준 변경 실험에도 필요합니다.
    # 3. changed_value의 기준은 원래 limit이고 changed_limit의 값 목록은 원래 values입니다. 반복 계산은 summarize에 맡깁니다.
    # BEGIN 20261218-I-01-03
    edited = values.copy()
    edited[-1] = replacement
    return {
        "baseline": summarize(values, limit),
        "changed_value": summarize(edited, limit),
        "changed_limit": summarize(values, other_limit),
    }
    # END 20261218-I-01-03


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

    # 화면에서만 반올림합니다. 파일에는 재계산할 수 있도록 원래 정밀도를 유지합니다.
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("저장 위치", output)
    print("reports/statistics_report.md에 결과와 해석을 기록하세요.")


if __name__ == "__main__":
    # VS Code에서 파일을 직접 실행해도 난이도 폴더의 공통 점검 모듈을 찾습니다.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common.progress import require

    require("20261218-I-01-01", "20261218-I-01-02", "20261218-I-01-03")
    main()

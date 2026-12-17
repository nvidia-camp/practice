"""4교시 · 실제 Wine의 이상치 후보 탐색 + 주 데이터 정제."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.config import LEVEL


import numpy as np
import pandas as pd
from common.config import output, save_csv, write_json, WINE, sha256
from common.context import get_context, record_stage, begin_stage
from common.loaders import load_wine
from common.plotting import plt, save_figure
from compare_cleaning import compare_cleaning
from clean_data import clean_project


def iqr_candidates(s, k=1.5):
    if s.empty or not np.isfinite(s).all() or not np.isfinite(k) or k < 0:
        raise ValueError("IQR 입력/계수 확인")

    # TODO 20261221-A-04-01 · 수치열 s에서 누적 비율 25%와 75%에 해당하는 값을 순서대로 구하세요. [필수]
    # 수행 · 작은 쪽을 q1, 큰 쪽을 q3에 담아 아래 경계 계산에 사용하세요.
    # 확인 · Wine magnesium의 q1은 88, q3은 107입니다.
    # BEGIN 20261221-A-04-01
    raise NotImplementedError("20261221-A-04-01 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-04-01

    # TODO 20261221-A-04-02 · 위에서 구한 두 사분위수로 중앙 50% 구간의 폭을 구하세요. [필수]
    # 수행 · 상위 사분위수에서 하위 사분위수를 뺀 값을 iqr에 담으세요.
    # 확인 · 기본 magnesium의 폭은 19입니다. 폭은 음수가 될 수 없습니다.
    # BEGIN 20261221-A-04-02
    raise NotImplementedError("20261221-A-04-02 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-04-02
    lower, upper = q1 - k * iqr, q3 + k * iqr

    # TODO 20261221-A-04-03 · s에서 lower 미만이거나 upper 초과인 값만 후보로 표시하세요. [필수]
    # 수행 · 행별 불리언 결과를 mask에 담으세요. 경계와 같은 값은 후보에서 제외하세요.
    # 확인 · 기본 경계는 59.5와 135.5입니다. 후보 4행은 검토를 위해 그대로 보존합니다.
    # BEGIN 20261221-A-04-03
    raise NotImplementedError("20261221-A-04-03 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-04-03
    return lower, upper, mask


def z_candidates(s, k=3.0):
    std = s.std(ddof=0)
    if s.empty or not np.isfinite(std) or std == 0:
        raise ValueError("Z-score 계산 불가: 표준편차 0 또는 유효하지 않음")

    # TODO 20261221-A-04-04 · s의 각 값이 평균에서 얼마나 떨어져 있는지를 앞에서 검사한 모집단 표준편차 std 단위로 나타내세요. [필수]
    # 수행 · 부호를 유지한 결과를 z에 담으세요. 절댓값은 다음 줄의 후보 판정에서만 사용합니다.
    # 확인 · 평균보다 작은 값은 음수입니다. 같은 값만 있는 열은 앞의 예외 처리로 중단됩니다.
    # BEGIN 20261221-A-04-04
    raise NotImplementedError("20261221-A-04-04 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-04-04
    return z, z.abs() > k


def wine_analysis(out):
    df = load_wine()
    s = df["magnesium"]
    lower, upper, mask = iqr_candidates(s)
    cand = df.loc[mask].copy()
    cand.insert(0, "source_index", cand.index)
    cand["rule_id"], cand["lower"], cand["upper"] = "OUT-001", lower, upper
    save_csv(cand, out / "outlier_candidates.csv")
    write_json(
        out / "outlier_summary.json",
        {
            "source": "Wine magnesium",
            "source_sha256": sha256(WINE),
            "k": 1.5,
            "lower": float(lower),
            "upper": float(upper),
            "candidates": int(mask.sum()),
            "values": sorted(cand.magnesium.tolist()),
            "policy": "review",
        },
    )
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(10.2, 3.9), gridspec_kw={"width_ratios": [1, 2.4]}
    )
    ax1.boxplot(s, whis=1.5)
    ax1.set(title="Box Plot (k=1.5)", ylabel="Magnesium", xticks=[1], xticklabels=["Wine"])
    ax2.scatter(s.index[~mask], s[~mask], s=14, alpha=0.7, label="In fence")
    ax2.scatter(s.index[mask], s[mask], s=22, color="C1", label="Candidate")
    for ax in (ax1, ax2):
        ax.axhline(lower, linestyle="--", color="C3")
        ax.axhline(upper, linestyle="--", color="C3")
        ax.grid(axis="y", alpha=0.25)
    ax2.set(title=f"{mask.sum()} candidates / {len(s)} rows", xlabel="Source index")
    ax2.legend(fontsize=9)
    save_figure(fig, out / "figures/iqr_boxplot.png")
    z, zmask = z_candidates(s)
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.5, 3.7))
    a.hist(z, bins=12, edgecolor="black", linewidth=0.5)
    a.set(title="Z-score distribution", xlabel="Z-score", ylabel="Count")
    b.scatter(z.index[~zmask], z[~zmask], s=14, label="In range")
    b.scatter(z.index[zmask], z[zmask], s=22, color="C1", label="Candidate")
    for k in [-3, 3]:
        a.axvline(k, linestyle="--", color="C3")
        b.axhline(k, linestyle="--", color="C3")
    b.set(title=f"{zmask.sum()} candidates (|z| > 3)", xlabel="Source index", ylabel="Z-score")
    b.legend(fontsize=9)
    save_figure(fig, out / "figures/zscore.png")
    compare_cleaning(s, lower, upper, out)
    return df


def scan_columns(df):
    records = []

    # TODO 20261221-A-04-05 · df에서 target을 제외한 수치 열을 순회하며 열마다 iqr_candidates를 호출하세요. [필수]
    # 수행 · 각 열의 이름·하한·상한·후보 수를 column, lower, upper, candidates 키로 묶어 records에 한 건씩 추가하세요.
    # 확인 · 기본 Wine은 13행이며 magnesium 행의 후보 수는 4입니다.
    # BEGIN 20261221-A-04-05
    raise NotImplementedError("20261221-A-04-05 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-04-05
    return pd.DataFrame(records)


def main():
    begin_stage(4)
    out = output(4)
    wine = wine_analysis(out / "wine")
    if LEVEL >= 2:
        save_csv(scan_columns(wine), out / "wine/all_columns_iqr.csv")
    ctx = get_context()
    clean_project(ctx, out)
    record_stage(
        ctx,
        out,
        ["cleaned.csv", "rejected_rows.csv", "duplicate_candidates.csv", "cleaning_summary.json"],
    )
    print("Wine 후보와 주 데이터 정제 결과를 별도 폴더에 저장했습니다.")


if __name__ == "__main__":
    main()

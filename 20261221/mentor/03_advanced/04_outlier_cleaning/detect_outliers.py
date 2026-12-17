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

    # 해설 20261221-A-04-01 · 제1·제3사분위수 계산 [필수]
    # 1. 극단적으로 큰 값의 영향을 줄여 분포의 중간 부분이 얼마나 퍼졌는지 봅니다.
    # 2. quantile에는 백분율을 0에서 1 사이의 비율로 전달합니다. 여러 비율의 결과는 요청 순서대로 꺼냅니다.
    # 3. 위치가 관측 사이에 놓이면 보간값이 나올 수 있습니다. 중간 단계에서 임의로 반올림하지 않습니다.
    # BEGIN 20261221-A-04-01
    q1, q3 = s.quantile([0.25, 0.75])
    # END 20261221-A-04-01

    # 해설 20261221-A-04-02 · 사분위 범위 계산 [필수]
    # 1. IQR은 양쪽 경계의 여유 폭을 정하는 기준이므로 측정값과 단위가 같습니다.
    # 2. q3에서 q1을 빼고 아래에서 k를 곱합니다. 기본 k=1.5이면 여유 폭은 28.5입니다.
    # 3. k가 커질수록 경계가 멀어져 같은 데이터에서 후보가 늘지 않습니다.
    # BEGIN 20261221-A-04-02
    iqr = q3 - q1
    # END 20261221-A-04-02
    lower, upper = q1 - k * iqr, q3 + k * iqr

    # 해설 20261221-A-04-03 · 경계 밖의 이상치 후보 찾기 [필수]
    # 1. 양쪽 꼬리를 함께 살피며 경계 자체는 정상 범위에 포함합니다.
    # 2. 각 비교를 괄호로 묶고 행별 OR 연산으로 연결합니다. 한 값이 두 경계 밖에 동시에 있을 수는 없습니다.
    # 3. 기본 후보는 136, 139, 151, 162입니다. 통계적 후보를 측정 오류로 단정해 삭제하지 않습니다.
    # BEGIN 20261221-A-04-03
    mask = (s < lower) | (s > upper)
    # END 20261221-A-04-03
    return lower, upper, mask


def z_candidates(s, k=3.0):
    std = s.std(ddof=0)
    if s.empty or not np.isfinite(std) or std == 0:
        raise ValueError("Z-score 계산 불가: 표준편차 0 또는 유효하지 않음")

    # 해설 20261221-A-04-04 · 모집단 기준 Z 점수 계산 [필수]
    # 1. 단위가 다른 수치도 평균에서 표준편차 몇 배만큼 떨어졌는지로 비교할 수 있습니다.
    # 2. 앞에서 ddof=0으로 모집단 표준편차를 구했습니다. 이 값이 0이면 나누기 전에 멈춥니다.
    # 3. 양쪽 꼬리를 찾기 위해 다음 줄에서 절댓값을 k와 비교합니다. 기본 기준은 3을 초과하는 경우입니다.
    # BEGIN 20261221-A-04-04
    z = (s - s.mean()) / std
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

    # 해설 20261221-A-04-05 · 수치 열별 이상치 요약표 구성 [필수]
    # 1. 라벨이 숫자로 저장돼 있어도 측정값처럼 해석할 수 없습니다. 열마다 척도도 다릅니다.
    # 2. select_dtypes로 숫자 열을 고르고 target을 뺍니다. errors="ignore"는 라벨이 없는 표도 처리하게 합니다.
    # 3. 열마다 새로 얻은 마스크의 참 개수를 합산합니다. 열별 후보 수를 더하면 같은 행이 여러 번 세어질 수 있습니다.
    # BEGIN 20261221-A-04-05
    for c in df.select_dtypes(include="number").columns.drop("target", errors="ignore"):
        lo, hi, mask = iqr_candidates(df[c])
        records.append(
            {"column": c, "lower": float(lo), "upper": float(hi), "candidates": int(mask.sum())}
        )
    # END 20261221-A-04-05
    return pd.DataFrame(records)


def main():
    begin_stage(4)
    out = output(4)
    # Wine에서 관찰한 4개 후보와 Iris에서 정제한 행 수는 서로 다른 자료에서 나온 수치입니다.
    # Wine 결과는 wine 하위 폴더에 두고, 5교시에는 주 프로젝트의 cleaned.csv만 전달합니다.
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

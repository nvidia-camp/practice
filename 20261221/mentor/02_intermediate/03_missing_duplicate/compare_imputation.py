"""26~27p · 교육용 사본의 결측 처리 비교. 실제 학습 데이터로 저장하지 않습니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import numpy as np
import pandas as pd
from common.loaders import load_wine
from common.config import save_csv
from common.plotting import plt, save_figure


def compare_imputation(out):
    original = load_wine()["magnesium"].iloc[:12].copy()
    missing = original.copy()
    missing.iloc[2] = np.nan

    # 해설 20261221-I-03-04 · 관측된 값의 평균으로 결측 대체 [필수]
    # 1. 가리기 전 원본으로 평균을 계산하면 실습에서 숨긴 값이 계산에 들어갑니다.
    # 2. mean은 기본적으로 결측을 제외합니다. fillna에 그 평균을 넘기면 빈 자리만 교체한 새 Series가 생깁니다.
    # 3. 행 삭제 결과는 11행, 평균 대체 결과는 12행입니다. 실제 모델에서는 훈련 데이터에서만 대체 기준을 구합니다.
    # BEGIN 20261221-I-03-04
    mean_filled = missing.fillna(missing.mean())
    # END 20261221-I-03-04
    variants = {
        "retain": missing,
        "drop": missing.dropna(),
        "mean": mean_filled,
        "median": missing.fillna(missing.median()),
    }
    bins = np.histogram_bin_edges(original, bins=8)
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.4), sharex=True, sharey=True)
    for ax, (name, values) in zip(axes.flat, {"original": original, **variants}.items()):
        ax.hist(values.dropna(), bins=bins, edgecolor="black", linewidth=0.5)
        ax.set_title(f"{name} (n={values.count()})")
        ax.set_xlabel("Magnesium")
        ax.grid(axis="y", alpha=0.25)
    axes.flat[-1].axis("off")
    fig.suptitle("Teaching copy - one value masked (not source quality)")
    save_figure(fig, out / "figures/missing_comparison.png")
    save_csv(
        pd.DataFrame(
            [
                {
                    "method": name,
                    "rows": len(v),
                    "observed": int(v.count()),
                    "mean": float(v.mean()),
                }
                for name, v in variants.items()
            ]
        ),
        out / "imputation_comparison.csv",
    )
    # 시간순 가상 예시. Wine 행 순서에는 시계열 보간을 적용하지 않습니다.
    s = pd.Series([20.0, np.nan, 26.0], index=[9, 10, 11])
    fig, ax = plt.subplots(figsize=(7.5, 3.3))
    ax.plot(s.index, s, "o-", label="Observed")
    ax.plot(s.index, s.ffill(), "o--", label="Forward fill")
    ax.plot(s.index, s.interpolate(), "s--", label="Linear interpolation")
    ax.set(
        title="Illustrative time series (not Wine)",
        xlabel="Hour",
        ylabel="Value",
        xticks=[9, 10, 11],
    )
    ax.legend()
    ax.grid(alpha=0.25)
    save_figure(fig, out / "figures/timeseries_missing.png")

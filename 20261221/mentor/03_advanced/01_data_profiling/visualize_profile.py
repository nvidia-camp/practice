"""강의 12p · 실제 Matplotlib Histogram / Box Plot / Bar Chart."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
import numpy as np
from common.plotting import plt, save_figure


def draw_profile(df, column, folder, label=None):
    s = pd.to_numeric(df[column], errors="coerce").dropna()
    s = s[np.isfinite(s)]
    if s.empty:
        print("그래프 생략: 유한 수치 없음", column)
        return
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(8.8, 4.4), sharex=True, gridspec_kw={"height_ratios": [3, 1]}
    )

    # 해설 20261221-A-01-06 · 분포와 상자 그림의 연계 [필수]
    # 1. 위 그래프로 관측이 몰린 구간을 보고 아래 그래프로 중앙값과 꼬리를 확인합니다.
    # 2. hist의 bins는 구간 수입니다. 12로 나누면 각 막대 높이가 그 구간의 관측 수가 됩니다.
    # 3. edgecolor와 linewidth는 막대 경계를 읽기 쉽게 합니다. 빈도 합은 정제된 s의 길이와 같습니다.
    # BEGIN 20261221-A-01-06
    ax1.hist(s, bins=12, edgecolor="black", linewidth=0.5)
    # END 20261221-A-01-06
    ax1.set(title=f"Distribution - {column}", ylabel="Count")
    ax1.grid(axis="y", alpha=0.25)
    ax2.boxplot(s, vert=False, whis=1.5)
    ax2.set_yticks([])
    ax2.set(xlabel=column)
    ax2.grid(axis="x", alpha=0.25)
    save_figure(fig, folder / "distribution.png")
    if label and label in df:
        counts = df[label].value_counts(dropna=False)
        fig, ax = plt.subplots(figsize=(7, 3.3))
        bars = ax.bar(counts.index.astype(str), counts.values)
        ax.bar_label(bars, padding=3)
        ax.set(
            title="Class distribution",
            xlabel="Class ID",
            ylabel="Count",
            ylim=(0, max(counts) * 1.2),
        )
        ax.grid(axis="y", alpha=0.25)
        save_figure(fig, folder / "class_distribution.png")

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

    # TODO 20261221-A-01-06 · 앞에서 유한한 숫자만 골라 둔 s로 히스토그램을 그리세요. [필수]
    # 수행 · 위쪽 축 ax1에 12개 구간의 빈도를 표시하세요. 아래쪽 상자 그림은 유지하세요.
    # 확인 · distribution.png에서 두 그래프의 가로축과 값의 범위를 비교하세요.
    # BEGIN 20261221-A-01-06
    raise NotImplementedError("20261221-A-01-06 · 이 줄을 구현 코드로 교체하세요.")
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

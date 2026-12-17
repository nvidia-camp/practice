"""37p · 실제 Wine에서 유지/삭제/Clipping 비교. 적용 결과는 분석용."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import numpy as np
import pandas as pd
from common.plotting import plt, save_figure
from common.config import save_csv


def compare_cleaning(s, lower, upper, out):
    clipped = s.clip(lower, upper)
    methods = {"retain": s.copy(), "drop": s[s.between(lower, upper)], "clip": clipped}
    bins = np.histogram_bin_edges(s, bins=12)
    fig, axes = plt.subplots(
        2, 1, figsize=(9.4, 4.6), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
    )
    for name, v in methods.items():
        axes[0].hist(v, bins=bins, histtype="step", linewidth=1.5, label=f"{name} (n={len(v)})")
    axes[0].legend()
    axes[0].set(ylabel="Count", title="Wine - policy comparison only")
    axes[1].boxplot(list(methods.values()), vert=False, whis=1.5)
    axes[1].set_yticks([1, 2, 3], labels=list(methods))
    axes[1].set(xlabel="Magnesium")
    save_figure(fig, out / "figures/cleaning_comparison.png")
    save_csv(
        pd.DataFrame(
            [
                {
                    "policy": k,
                    "rows": len(v),
                    "mean": float(v.mean()),
                    "changed_values": int((v != s.loc[v.index]).sum()),
                    "removed_rows": len(s) - len(v),
                }
                for k, v in methods.items()
            ]
        ),
        out / "policy_comparison.csv",
    )

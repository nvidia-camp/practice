"""37p · 실제 Wine에서 유지/삭제/Clipping 비교. 적용 결과는 분석용."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import numpy as np
import pandas as pd
from common.plotting import plt, save_figure
from common.config import save_csv


def compare_cleaning(s, lower, upper, out):

    # 해설 20261221-A-04-06 · 행을 보존한 경계값 조정 [필수]
    # 1. 값을 제한하는 정책과 행을 삭제하는 정책이 분포에 미치는 효과를 비교합니다.
    # 2. clip은 하한과 상한을 차례로 받습니다. 원본을 그대로 두므로 뒤에서 변경된 위치를 셀 수 있습니다.
    # 3. 같은 구간으로 그린 그래프에서 유지 178행, 삭제 174행, 경계 조정 178행의 차이를 비교합니다.
    # BEGIN 20261221-A-04-06
    clipped = s.clip(lower, upper)
    # END 20261221-A-04-06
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

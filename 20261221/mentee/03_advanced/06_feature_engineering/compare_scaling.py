"""52p · 실제 Wine 값의 Scaling 시연. 학습용 변환은 저장하지 않습니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


from common.loaders import load_wine
from common.plotting import plt, save_figure


def compare_scaling(out):
    s = load_wine()["magnesium"]
    if s.std(ddof=0) == 0 or s.max() == s.min():
        raise ValueError("상수 열: Scaling 분모가 0")

    # TODO 20261221-A-06-04 · Wine의 s에서 평균을 빼고 모집단 표준편차로 나눠 z에 담으세요. [필수]
    # 수행 · 원래 s와 아래 Min-Max 계산은 유지하세요. 결과는 분포 비교에만 사용합니다.
    # 확인 · z의 평균은 약 0, 모집단 표준편차는 약 1입니다. scaling_comparison.png를 확인하세요.
    # BEGIN 20261221-A-06-04
    raise NotImplementedError("20261221-A-06-04 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-06-04
    mm = (s - s.min()) / (s.max() - s.min())
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.5), sharey=True)
    for ax, v, name in zip(axes, [s, z, mm], ["Original", "Standardization", "Min-Max"]):
        ax.hist(v, bins=12, edgecolor="black", linewidth=0.5)
        ax.set(title=name, xlabel="Magnesium" if name == "Original" else "Scaled value")
        ax.grid(axis="y", alpha=0.25)
    axes[0].set_ylabel("Count")
    fig.suptitle("Demonstration only - fit on Train in model development")
    save_figure(fig, out / "figures/scaling_comparison.png")


def compare_transformations(out):
    """50~51p · 실제 Iris의 단위 변환 및 Encoding 비교. 본 모델 입력에는 포함하지 않습니다."""
    import pandas as pd
    from common.loaders import load_iris
    from common.config import save_csv, SPECIES

    iris = load_iris()
    # cm 원천과 mm 변환본을 함께 보존합니다.
    units = iris[["sepal_length_cm", "petal_length_cm"]].copy()
    units["sepal_length_mm"] = units["sepal_length_cm"] * 10
    units["petal_length_mm"] = units["petal_length_cm"] * 10
    save_csv(units, out / "unit_conversion_demo.csv")
    species = iris["target"].map(SPECIES).rename("species")
    encoded = pd.get_dummies(species, prefix="species", dtype=int)
    save_csv(pd.concat([species, encoded], axis=1), out / "label_encoding_demo.csv")
    # 라벨 표현을 설명하기 위한 시연입니다. Iris 분류의 X에 이 값을 넣지 않습니다.

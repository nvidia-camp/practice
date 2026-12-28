"""학습 중에는 창을 띄우지 않습니다. 모든 그림은 outputs 아래에 저장합니다."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch
import numpy as np
import config as C
from utils.core import output

fonts = {f.name for f in font_manager.fontManager.ttflist}
for family in ("Malgun Gothic", "AppleGothic", "Noto Sans CJK KR", "NanumGothic"):
    if family in fonts:
        plt.rcParams["font.family"] = family
        break
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 12})
INK, BLUE, TEAL, RUST = "#17314E", "#346FA8", "#087C73", "#B34A20"


def page(title, lead, size=(12, 6.6)):
    fig = plt.figure(figsize=size, facecolor="#FFFFFF")
    fig.text(.065, .93, f"DAY 06     /     AI CORE      ·      {C.LEVEL.upper()}",
             fontsize=11, color=TEAL, weight="bold")
    fig.text(.065, .845, title, fontsize=22, weight="bold", color=INK)
    fig.text(.065, .78, lead, fontsize=12, color="#475F77")
    ax = fig.add_axes([.10, .15, .84, .56])
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#D2DDE8")
    ax.tick_params(length=0, colors=INK, pad=8)
    ax.grid(axis="y", color="#E1E9F1", linewidth=.85)
    ax.set_axisbelow(True)
    return fig, ax


def finish(fig, name):
    fig.savefig(output() / name, dpi=135, facecolor="white", bbox_inches="tight", pad_inches=.32)
    plt.close(fig)


def structure(layers, n_inputs, count):
    fig, ax = page("측정값이 품종별 점수가 되는 과정" if C.DATA_PATH.endswith("wine_measurements.csv")
                   else "입력이 분류 점수가 되는 과정",
                   f"학습 파라미터 {count:,}개    ·    원은 뉴런 일부, 숫자는 전체 특징 수를 나타냅니다.",
                   (15, 7.5))
    ax.set_position([.045, .16, .92, .55])
    ax.axis("off")
    ax.set_ylim(-1.05, 1.17)
    cols = [("입력", n_inputs)] + layers
    ax.set_xlim(-.5, len(cols) - .5)
    prev = []
    for j, (name, width) in enumerate(cols):
        points = np.linspace(-.49, .49, min(7, width))
        for y1 in prev:
            for y2 in points:
                ax.plot([j-1, j], [y1, y2], color="#9BB8D5", lw=.8, alpha=.56, zorder=0)
        color = RUST if j == 0 else TEAL if j == len(cols)-1 else BLUE
        ax.scatter([j] * len(points), points, s=132, color=color, edgecolors="white", zorder=4)
        label = name.replace("blocks.", "B").replace(".down.0", "\ndown.0").replace(".up", "\nup")
        ax.text(j, -.66, label, color=INK, ha="center", va="top", fontsize=11, weight="bold")
        ax.text(j, .60, str(width), color=color, ha="center", weight="bold", fontsize=14)
        if name.endswith(".up"):
            # 블록 입력은 축소 전 열에서 가져와 확장 후의 같은 크기 벡터에 더합니다.
            ax.add_patch(FancyArrowPatch((j-2, .735), (j, .735), color=RUST, linewidth=2,
                                        arrowstyle="-|>", mutation_scale=14, connectionstyle="arc3,rad=-.38"))
            ax.text(j-1, .80, "입력 더하기", fontsize=10, ha="center", color=RUST)
        prev = points
    footer = {"basic": "fc1과 fc2 뒤에 ReLU를 적용합니다.",
              "Intermediate": "first와 second의 순서는 Linear → BatchNorm → ReLU → Dropout입니다.",
              "Advanced": "B0~B2는 잔차 블록입니다. 각 블록이 계산한 값과 원래 입력을 더한 뒤 ReLU를 적용합니다."}
    fig.text(.065, .075, footer[C.LEVEL] + "   세부 연산은 layer_shapes.csv에서 확인합니다.", color=INK)
    finish(fig, "model_structure.png")


def curves(rows, best):
    for suffix, key, label in [("accuracy", "acc", "정확도"), ("loss", "loss", "손실")]:
        def stat(x):
            return f"{x:.1%}" if key == "acc" else f"{x:.4f}"
        before = stat(rows[0]["val_"+key])
        chosen = stat(rows[best]["val_"+key])
        fig, ax = page(f"훈련과 검증 {label}", f"검증 {label}    {before} → {chosen}     ·     세로선은 검증 손실이 가장 낮은 {best}회입니다.")
        x = [r["epoch"] for r in rows]
        for source, color, name in [("train", BLUE, "훈련"), ("val", TEAL, "검증")]:
            ax.plot(x, [r[source+"_"+key] for r in rows], color=color, lw=2.3, label=name)
        ax.axvline(best, lw=1.25, color=RUST, ls="--")
        ax.scatter([best], [rows[best]["val_"+key]], s=82, color=RUST, edgecolors="white", zorder=5)
        ax.set_xlabel("학습 회차  (0은 학습 전)", labelpad=9)
        if key == "acc":
            from matplotlib.ticker import PercentFormatter
            ax.set_ylim(0, 1.05)
            ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        else:
            ax.set_ylim(bottom=0)
        ax.legend(loc="best", ncol=2, frameon=False)
        finish(fig, suffix+"_curve.png")


def gradients(values):
    fig, ax = page("첫 훈련 배치의 층별 기울기", "선형층의 가중치 기울기를 제곱해 합한 뒤 제곱근을 구한 값입니다. 편향은 제외했습니다.")
    ax.set_position([.245, .10, .64, .60])
    ax.grid(False)
    ax.barh(list(values), list(values.values()), color=[TEAL]+[BLUE]*(len(values)-1), height=.54)
    ax.invert_yaxis()
    ax.set_xlim(0, max(1e-9, max(values.values())*1.19))
    ax.set_xticks([])
    for j, v in enumerate(values.values()):
        ax.text(v, j, f"  {v:.4f}", va="center", color=INK)
    finish(fig, "gradient_norm.png")


def heatmap(cm, labels):
    k = len(labels)
    fig, ax = page("시험 데이터에서 확인한 신경망 예측", "행은 실제 분류, 열은 예측 분류입니다. 대각선을 벗어난 수가 오답 건수입니다.", (10, 8.6))
    ax.set_position([.17, .15, .69, .56])
    ax.grid(False)
    ax.imshow(cm, cmap="Blues", interpolation="nearest", vmin=0)
    names = [s if len(s)<13 else s[:10]+"…" for s in labels]
    if k <= 18:
        ax.set_xticks(range(k), names, rotation=30 if k>5 or max(map(len,names))>7 else 0)
        ax.set_yticks(range(k), names)
        for i, j in np.ndindex(cm.shape):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center", weight="bold",
                    fontsize=max(8, 16-k//2), color="white" if cm[i,j] > .55*cm.max() else INK)
    else:
        ax.set_xticks([])
        ax.set_yticks([])
    ax.set(xlabel="예측", ylabel="실제")
    finish(fig, "confusion_matrix.png")

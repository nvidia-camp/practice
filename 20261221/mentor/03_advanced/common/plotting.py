"""Matplotlib 기본 테마. GUI 없이도 PNG를 생성합니다."""

from pathlib import Path
import os
import matplotlib

# VS Code GUI 창도 확인하려면 실행 전 SHOW_PLOTS=1을 설정합니다.
if os.environ.get("SHOW_PLOTS") != "1":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.style.use("default")


def save_figure(fig, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=140, facecolor="white")
    if os.environ.get("SHOW_PLOTS") == "1":
        plt.show()
    plt.close(fig)

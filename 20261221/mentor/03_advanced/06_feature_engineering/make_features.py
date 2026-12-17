"""6교시 · 행 단위 파생 특성. 전체 통계에 fit하지 않습니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.config import LEVEL


import numpy as np
from common.config import output, save_csv, write_json
from common.context import get_context, load_stage, record_stage, begin_stage
from common.plotting import plt, save_figure
from compare_scaling import compare_scaling


def make_features(merged, schema):
    df = merged.copy()
    # 각 항목의 left와 right는 입력 열 이름이고 op는 연산 종류입니다. 설정을 바꾸면 같은 반복문을 재사용합니다.
    # 원천 ID와 품종명은 추적에 필요해도 모델의 입력으로 쓰면 안 됩니다. 품종명은 정답을 드러냅니다.
    for f in schema["features"]:
        a, b = df[f["left"]], df[f["right"]]
        if f["op"] == "mul":
            # 해설 20261221-A-06-01 · 꽃잎 면적의 대용 특성 생성 [필수]
            # 1. 길이와 폭을 함께 반영하는 값을 만듭니다. 직사각형으로 근사한 넓이이므로 실제 윤곽 면적과 구분합니다.
            # 2. 같은 표에서 꺼낸 두 Series의 인덱스가 같아 관측별로 곱해집니다. cm와 cm의 곱은 cm²입니다.
            # 3. 공통 저장 줄에서 f의 name으로 새 열을 만듭니다. 연산과 열 이름을 분리하면 다른 스키마에서도 재사용할 수 있습니다.
            # BEGIN 20261221-A-06-01
            v = a * b
            # END 20261221-A-06-01
        elif f["op"] == "div":
            # 해설 20261221-A-06-02 · 분모를 검사한 뒤 비율 계산 [필수]
            # 1. 비율은 같은 단위끼리 비교하므로 크기에 관계없이 형태를 설명할 수 있습니다.
            # 2. eq로 0인 행을 표시하고 any로 하나라도 존재하는지 확인합니다. 0에 작은 값을 더하면 특성의 정의가 달라집니다.
            # 3. 7교시에서 원천 열로 같은 비율을 다시 계산합니다. 분자와 분모를 뒤집으면 이 검증에서 드러납니다.
            # BEGIN 20261221-A-06-02
            if b.eq(0).any():
                raise ValueError("분모가 0인 파생 특성")
            v = a / b
            # END 20261221-A-06-02
        elif f["op"] == "add":
            v = a + b
        else:
            v = a - b

        # 해설 20261221-A-06-03 · 파생 특성의 유한성 검사 [필수]
        # 1. 유한한 입력끼리 곱해도 표현 범위를 넘으면 무한대가 생길 수 있습니다.
        # 2. isfinite는 각 원소가 유한한지를 표시합니다. all로 묶으면 열 전체가 유효할 때에만 참입니다.
        # 3. 연산 종류마다 같은 검사를 반복하지 않도록 분기 직후의 공통 경로에서 검사합니다.
        # BEGIN 20261221-A-06-03
        if not np.isfinite(v).all():
            raise ValueError("파생 변수 유한값 위반")
        # END 20261221-A-06-03
        df[f["name"]] = v
    return df


def feature_plot(df, schema, out):
    fields = [f["name"] for f in schema["features"]]
    if len(fields) < 2 or df.empty:
        return
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.9))
    group = schema.get("lookup_field")
    if group and group in df:
        for name, part in df.groupby(group):
            ax1.scatter(part[fields[0]], part[fields[1]], s=22, alpha=0.7, label=name)
        ax1.legend(fontsize=9)
    else:
        ax1.scatter(df[fields[0]], df[fields[1]], s=22, alpha=0.7)
    ax1.set(title="Derived features", xlabel=fields[0], ylabel=fields[1])
    ax2.hist(df[fields[0]], bins=12, edgecolor="black", linewidth=0.5)
    ax2.set(title="Feature distribution", xlabel=fields[0], ylabel="Count")
    for ax in (ax1, ax2):
        ax.grid(alpha=0.22)
    save_figure(fig, out / "figures/feature_distribution.png")


def main():
    begin_stage(6)
    ctx = get_context()
    merged = load_stage(ctx, 5, "merged.csv")
    df = make_features(merged, ctx.schema)
    out = output(6)
    save_csv(df, out / "features.csv")
    feature_plot(df, ctx.schema, out)
    if LEVEL >= 2:
        compare_scaling(out / "demonstration")
        from compare_scaling import compare_transformations

        compare_transformations(out / "demonstration")
    record_stage(ctx, out, ["features.csv"])
    print("파생 결과:", df.shape)


if __name__ == "__main__":
    main()

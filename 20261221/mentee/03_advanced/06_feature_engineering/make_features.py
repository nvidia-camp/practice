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
    for f in schema["features"]:
        a, b = df[f["left"]], df[f["right"]]
        if f["op"] == "mul":
            # TODO 20261221-A-06-01 · 스키마가 고른 입력 열 a와 b의 같은 행끼리 곱하세요. [필수]
            # 수행 · 원래 인덱스를 유지한 결과를 v에 담으세요. 열 이름을 직접 고정하지 마세요.
            # 확인 · 기본 첫 행의 길이 1.4와 폭 0.2에서 약 0.28이 나옵니다.
            # BEGIN 20261221-A-06-01
            raise NotImplementedError("20261221-A-06-01 · 이 줄을 구현 코드로 교체하세요.")
            # END 20261221-A-06-01
        elif f["op"] == "div":
            # TODO 20261221-A-06-02 · 분모 b의 어느 행에라도 0이 있으면 나누기 전에 ValueError로 중단하세요. [필수]
            # 수행 · 모두 통과하면 같은 행에서 a를 b로 나눈 값을 v에 담으세요. 분모를 임의로 바꾸지 마세요.
            # 확인 · Iris 첫 행의 비율은 약 7입니다. 분모가 0인 예는 단위 테스트로 확인하세요.
            # BEGIN 20261221-A-06-02
            raise NotImplementedError("20261221-A-06-02 · 이 줄을 구현 코드로 교체하세요.")
            # END 20261221-A-06-02
        elif f["op"] == "add":
            v = a + b
        else:
            v = a - b

        # TODO 20261221-A-06-03 · 각 연산으로 얻은 v의 전체 값을 새 열에 대입하기 전에 검사하세요. [필수]
        # 수행 · 결측이나 양·음의 무한대가 하나라도 있으면 ValueError로 중단하세요.
        # 확인 · 모든 값이 유한할 때만 다음 줄에서 새 열을 저장합니다.
        # BEGIN 20261221-A-06-03
        raise NotImplementedError("20261221-A-06-03 · 이 줄을 구현 코드로 교체하세요.")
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

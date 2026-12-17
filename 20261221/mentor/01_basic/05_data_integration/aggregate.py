"""5교시 · 4교시 정제본을 불러와 결합·집계."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.config import LEVEL


from common.context import get_context, load_stage, record_stage, begin_stage
from common.config import output, save_csv, write_json
from common.plotting import plt, save_figure
from merge_labels import merge_labels


def aggregate(df, schema, out):
    label = schema.get("label")
    field = schema["analysis_column"]
    if not label or not schema.get("lookup"):
        # 분류 라벨이 없는 경우 전체 수치 요약만 생성합니다.
        stats = df[field].describe().rename("value").rename_axis("statistic").reset_index()
        save_csv(stats, out / "numeric_summary.csv")
        return
    group = schema["lookup_field"]

    # 해설 20261221-B-05-02 · 클래스별 네 가지 통계 집계 [필수]
    # 1. 그룹 요약을 저장한 뒤 같은 표로 평균 막대그래프를 만듭니다. CSV와 그래프에서 같은 열 이름을 씁니다.
    # 2. groupby의 sort=False는 등장 순서를 유지합니다. agg에서 size는 그룹 행 수를 세고 mean·min·max는 값을 요약합니다.
    # 3. 결측도 포함한 행 수를 세려고 size를 사용합니다. reset_index로 그룹명을 일반 열로 돌려놓습니다.
    # BEGIN 20261221-B-05-02
    summary = (
        df.groupby(group, sort=False)[field]
        .agg(count="size", mean="mean", minimum="min", maximum="max")
        .reset_index()
    )
    # END 20261221-B-05-02
    # 이 표는 그래프와 보고서가 함께 사용하므로 열 누락을 저장 전에 찾습니다.
    if list(summary.columns) != [group, "count", "mean", "minimum", "maximum"]:
        raise ValueError(
            "20261221-B-05-02 · 그룹 열과 건수, 평균, 최솟값, 최댓값의 이름과 순서를 확인하세요."
        )
    if int(summary["count"].sum()) != len(df):
        raise ValueError("20261221-B-05-02 · 그룹별 건수 합이 결합 행 수와 다릅니다.")
    save_csv(summary, out / "class_summary.csv")
    fig, ax = plt.subplots(figsize=(8.8, 3.4))
    bars = ax.bar(summary[group], summary["mean"])
    ax.bar_label(bars, fmt="%.3f", padding=3)
    ax.set(title=f"{field} - Mean by class", xlabel="Class", ylabel=field)
    ax.grid(axis="y", alpha=0.25)
    if len(summary) and summary["mean"].min() >= 0:
        ax.set_ylim(0, max(float(summary["mean"].max()) * 1.2, 0.1))
    save_figure(fig, out / "figures/class_summary.png")


def main():
    begin_stage(5)
    ctx = get_context()
    clean = load_stage(ctx, 4, "cleaned.csv")
    if clean.empty:
        raise ValueError("정제 결과가 비어 있습니다. 4교시 격리 결과를 확인하세요.")
    merged, report = merge_labels(clean, ctx.schema)
    out = output(5)
    save_csv(merged, out / "merged.csv")
    write_json(out / "merge_report.json", {**ctx.evidence(), **report})
    aggregate(merged, ctx.schema, out)
    if LEVEL >= 2:
        from flatten_geo import flatten_geo

        flatten_geo(out)
        from compare_excel import compare_excel

        compare_excel(out)
    record_stage(ctx, out, ["merged.csv", "merge_report.json"])
    print(report)


if __name__ == "__main__":
    main()

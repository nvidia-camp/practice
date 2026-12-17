"""8교시 · 전처리 Pipeline 통합. 이전 교시에서 만든 함수를 다시 실행합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import tempfile
import argparse
from datetime import datetime, timezone
import pandas as pd
from common.config import ROOT, PERIODS, output, write_json, save_csv, sha256, logical_path
from common.context import get_context, load_stage
from check_progress import inspect_tasks
from verify_outputs import verify_files, inventory
from common.plotting import plt, save_figure

# 숫자로 시작하는 교시 폴더는 일반 import 문에서 패키지명이 될 수 없습니다.
# 각 교시의 구현 파일을 재사용하기 위해 폴더를 명시적으로 추가합니다.
for period in [3, 4, 5, 6, 7]:
    sys.path.insert(0, str(ROOT / PERIODS[period - 1]))
from clean_data import clean_project
from merge_labels import merge_labels
from aggregate import aggregate
from make_features import make_features, feature_plot
from quality_check import assess, save_report


def draw_comparison(ctx, result, out):
    # 실제 실행 결과에서 행/열을 읽습니다. 150, 9를 고정하지 않습니다.
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.3))
    for ax, values, title in [
        (axes[0], [result["input_rows"], result["processed_rows"]], "Row count"),
        (axes[1], [result["input_columns"], result["processed_columns"]], "Column count"),
    ]:
        bars = ax.bar(["Raw", "Processed"], values)
        ax.bar_label(bars, padding=3)
        ax.set(title=title, ylim=(0, max(max(values) * 1.2, 1)))
        ax.grid(axis="y", alpha=0.25)
    save_figure(fig, out / "figures/preprocessing_comparison.png")


def run(project=None, compare_previous=False, *, destination=None):
    out = Path(tempfile.mkdtemp(prefix="preprocess_", dir=destination if destination is not None else output(8)))
    manifest = {
        "run_id": out.name,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "status": "running",
        "approved": False,
        "stage": "load",
        "files": {},
    }
    try:
        # 사전 점검은 이번 교시의 미완성 위치를 번호순으로 한 번에 알려 줍니다.
        manifest["stage"] = "preflight"
        _, unfinished = inspect_tasks(8, start=8)
        if unfinished:
            raise ValueError("8교시 미완성 또는 문법 오류 — " + " / ".join(unfinished))
        manifest["stage"] = "load"
        ctx = get_context(project)
        manifest.update(ctx.evidence())
        manifest["stage"] = "clean"

        # TODO 20261221-A-08-01 · 현재 입력과 규칙이 담긴 ctx, 이번 실행의 저장 폴더 out으로 4교시 clean_project를 호출하세요. [필수]
        # 수행 · 정제본 clean, 격리본 rejected, 동일값 후보 candidates 순서로 세 결과를 받으세요.
        # 확인 · 기본 결과는 150행, 0행, 2행입니다. 후보 2행은 이미 정제본에 포함돼 있습니다.
        # BEGIN 20261221-A-08-01
        raise NotImplementedError("20261221-A-08-01 · 이 줄을 구현 코드로 교체하세요.")
        # END 20261221-A-08-01
        if clean.empty:
            raise ValueError("정제 후 빈 데이터: 내보내기 중단")
        manifest["stage"] = "integrate"

        # TODO 20261221-A-08-02 · 5교시 merge_labels에 정제본 clean과 현재 규칙 ctx.schema를 전달하세요. [필수]
        # 수행 · 반환되는 결합 표를 merged에, 결합 건수와 상태를 담은 사전을 merge_report에 받으세요.
        # 확인 · 다음 두 저장 줄에서 각각 merged.csv와 merge_report.json으로 기록되는지 확인하세요.
        # BEGIN 20261221-A-08-02
        raise NotImplementedError("20261221-A-08-02 · 이 줄을 구현 코드로 교체하세요.")
        # END 20261221-A-08-02
        save_csv(merged, out / "merged.csv")
        write_json(out / "merge_report.json", merge_report)
        aggregate(merged, ctx.schema, out)
        manifest["stage"] = "features"
        processed = make_features(merged, ctx.schema)
        manifest["stage"] = "validate"
        result = assess(ctx, clean, rejected, candidates, processed)
        save_report(result, out)
        if result["status"] == "failed":
            raise ValueError("필수 품질 기준 실패: processed.csv 미생성")
        if compare_previous:
            manifest["stage"] = "compare"
            previous = load_stage(ctx, 6, "features.csv")

            # TODO 20261221-A-08-03 · 6교시에서 읽은 previous와 통합 실행의 processed를 행·열 순서와 값까지 비교하세요. [필수]
            # 수행 · 자료형 차이는 허용하며 상대 허용오차 1e-9, 절대 허용오차 1e-10을 적용하세요. 다르면 AssertionError로 중단하세요.
            # 확인 · --compare-previous로 실행했을 때 비교를 통과한 경우에만 다음 줄이 pass를 기록합니다.
            # BEGIN 20261221-A-08-03
            raise NotImplementedError("20261221-A-08-03 · 이 줄을 구현 코드로 교체하세요.")
            # END 20261221-A-08-03
            manifest["previous_stage_comparison"] = "pass"
        else:
            manifest["previous_stage_comparison"] = "not_requested"
        manifest["stage"] = "export"
        draw_comparison(ctx, result, out)
        feature_plot(processed, ctx.schema, out)
        # 마지막 순간까지 원천이 바뀌지 않았는지 확인합니다.
        if sha256(ctx.source) != ctx.source_hash:
            raise ValueError("원천 변경: 내보내기 중단")
        save_csv(processed, out / "processed.csv")
        manifest["stage"] = "evidence"
        # TODO 20261221-A-08-04 · out 아래 하위 폴더까지 모든 일반 파일을 수집하세요. 루트의 preprocessing_manifest.json 자체는 제외하세요. [필수]
        # 수행 · out 기준 상대 경로를 슬래시 형식의 키로, sha256 함수로 구한 해시를 값으로 묶어 manifest의 files에 저장하세요.
        # 확인 · processed.csv와 figures 폴더의 그림도 포함하세요. 기본 실행은 13개이며 고정 개수로 작성하지 마세요.
        # BEGIN 20261221-A-08-04
        raise NotImplementedError("20261221-A-08-04 · 이 줄을 구현 코드로 교체하세요.")
        # END 20261221-A-08-04
        # 기록 누락이나 잘못된 지문도 같은 실행 안에서 실패로 처리합니다.
        verify_files(out, manifest["files"])
        manifest.update(
            status=result["status"],
            stage="completed",
            input_rows=result["input_rows"],
            processed_rows=result["processed_rows"],
            processed_columns=result["processed_columns"],
            rejected_rows=result["rejected_rows"],
            duplicate_candidates=result["duplicate_candidates"],
            delivery="review_only",
            approved=False,
        )
    except Exception as exc:
        # 가장 먼저 발생한 오류를 보존합니다. 미완성 과제를 다시 부르지 않습니다.
        manifest.update(
            status="failed",
            error_type=type(exc).__name__,
            error=str(exc),
            delivery="blocked",
            approved=False,
            files={},
        )
        try:
            (out / "processed.csv").unlink(missing_ok=True)
            for name in sorted(inventory(out)):
                manifest["files"][name] = sha256(out / name)
        except Exception as secondary:
            manifest["evidence_error"] = str(secondary)

    # 실패했을 때에도 학생 구현과 독립적으로 기록을 저장합니다.
    manifest["finished_at"] = datetime.now(timezone.utc).isoformat()
    temp_path = out / ".manifest.tmp"
    try:
        write_json(temp_path, manifest)
        temp_path.replace(out / "preprocessing_manifest.json")
    except OSError as err:
        (out / "processed.csv").unlink(missing_ok=True)
        raise OSError(
            f"실행 기록 저장 실패 — {manifest.get('error', '저장 경로와 권한 확인')}"
        ) from err
    return out, manifest


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--project", type=Path)
    p.add_argument("--compare-previous", action="store_true")
    args = p.parse_args()
    out, m = run(args.project, args.compare_previous)
    print("상태:", m["status"], "경로:", logical_path(out))
    if m["status"] == "failed":
        print("오류:", m.get("error"))
        raise SystemExit(1)
    print("검토용 데이터입니다. 승인 전 실제 학습/적재하지 않습니다.")


if __name__ == "__main__":
    main()

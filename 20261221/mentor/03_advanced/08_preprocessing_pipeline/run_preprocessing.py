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

        # 해설 20261221-A-08-01 · 정제 결과와 검토 후보의 분리 [필수]
        # 1. 같은 함수를 다시 호출해야 개별 교시와 통합 실행에서 정제 기준이 어긋나지 않습니다.
        # 2. ctx는 원천과 스키마를 함께 전달합니다. out은 실행마다 달라 이전 실행의 증빙을 덮어쓰지 않습니다.
        # 3. 정제본만 결합하고 격리본과 후보는 품질 보고에 다시 사용합니다. 빈 정제본은 다음 검사에서 중단합니다.
        # BEGIN 20261221-A-08-01
        clean, rejected, candidates = clean_project(ctx, out)
        # END 20261221-A-08-01
        if clean.empty:
            raise ValueError("정제 후 빈 데이터: 내보내기 중단")
        manifest["stage"] = "integrate"

        # 해설 20261221-A-08-02 · 결합 표와 결합 보고서 전달 [필수]
        # 1. 결합 표는 특성 생성에 쓰고 보고서는 어떤 키가 연결됐는지 검증하는 근거로 씁니다.
        # 2. 함수가 두 결과를 순서대로 반환하므로 변수도 같은 순서로 받습니다. 원천을 다시 넘기면 격리했던 행이 돌아옵니다.
        # 3. 기본 Iris의 미매칭은 0건입니다. 매핑이 없는 자율 데이터에서는 해당 없음 상태로 원래 표를 전달합니다.
        # BEGIN 20261221-A-08-02
        merged, merge_report = merge_labels(clean, ctx.schema)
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

            # 해설 20261221-A-08-03 · 6교시 산출물과 통합 결과 대조 [필수]
            # 1. 동일한 원천과 규칙으로 만든 두 결과가 같아야 교시별 처리를 통합해도 안심할 수 있습니다.
            # 2. assert_frame_equal은 열 이름과 순서도 확인합니다. check_dtype=False는 CSV를 다시 읽으며 생긴 자료형 차이를 허용합니다.
            # 3. rtol과 atol로 실수 차이를 제한합니다. 불일치 예외는 공통 실패 처리로 보내 가공본 전달을 차단합니다.
            # BEGIN 20261221-A-08-03
            pd.testing.assert_frame_equal(
                previous, processed, check_dtype=False, rtol=1e-9, atol=1e-10
            )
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
        # 해시 계산도 실패할 수 있는 처리 단계입니다. try 안에 두면 실패 시 가공본을 회수하고 첫 오류를 저장할 수 있습니다.
        # 예외 처리 뒤에는 학생 구현을 다시 호출하지 않으므로 원래 오류가 다른 예외에 가려지지 않습니다.
        manifest["stage"] = "evidence"
        # 해설 20261221-A-08-04 · 실행 산출물의 상대 경로와 해시 기록 [필수]
        # 1. 실행 폴더를 옮겨도 검증할 수 있도록 실행 폴더 기준으로 파일과 지문을 짝짓습니다.
        # 2. rglob은 하위 경로까지 찾습니다. is_file로 폴더를 빼고 relative_to와 as_posix로 경로 표기를 통일합니다.
        # 3. 기록 파일은 작성할 때 내용이 바뀌므로 자체 해시를 넣지 않습니다. 저장이 끝나면 별도 검증기가 실제 목록과 대조합니다.
        # BEGIN 20261221-A-08-04
        manifest["files"] = {
            p.relative_to(out).as_posix(): sha256(p)
            for p in sorted(out.rglob("*"))
            if p.is_file() and p != out / "preprocessing_manifest.json"
        }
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

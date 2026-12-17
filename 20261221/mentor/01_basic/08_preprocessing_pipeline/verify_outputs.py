"""파일 무결성, 전처리 완료, 승인 상태를 각각 확인합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import argparse
import pandas as pd
from common.config import output, read_json, sha256

MANIFEST = "preprocessing_manifest.json"


def inventory(folder):
    """검증 시에는 실행 기록을 그대로 믿지 않고 실제 폴더를 다시 읽습니다."""
    names = set()
    for path in folder.rglob("*"):
        if path.is_file() and path != folder / MANIFEST:
            if not path.resolve().is_relative_to(folder.resolve()):
                raise ValueError("실행 폴더 외부에 있는 파일은 검증할 수 없습니다.")
            names.add(path.relative_to(folder).as_posix())
    return names


def verify_files(folder, files):
    actual = inventory(folder)
    if not isinstance(files, dict) or actual != set(files):
        raise ValueError(
            "기록과 실제 파일 목록이 다릅니다. 하위 폴더와 기록 파일 제외 여부를 확인하세요."
        )
    for name in sorted(actual):
        if sha256(folder / name) != files[name]:
            raise ValueError(f"파일 무결성 검사 실패 — {name}")


# 파일 목록과 해시가 맞더라도 전처리 자체가 중단됐을 수 있습니다. 따라서 무결성 다음에 상태를 확인합니다.
# 실패 기록을 진단할 때만 evidence_only를 사용하고, 수업 완료 확인에는 require_comparison을 사용합니다.
def verify(folder, *, evidence_only=False, require_comparison=False):
    folder = Path(folder)
    if not (folder / MANIFEST).is_file():
        raise ValueError("실행 기록이 없습니다. 8교시의 첫 오류를 해결하고 다시 실행하세요.")
    m = read_json(folder / MANIFEST)
    verify_files(folder, m["files"])
    if m.get("status") == "failed":
        if (
            (folder / "processed.csv").exists()
            or m.get("approved") is not False
            or m.get("delivery") != "blocked"
        ):
            raise ValueError("실패한 실행에서 가공본 또는 전달 가능 상태를 발견했습니다.")
        if not evidence_only:
            raise ValueError(
                f"전처리 실패 · {m.get('stage')} 단계 · {m.get('error', '실행 기록 확인')}"
            )
        return m
    if m.get("status") not in {"pass", "review_required"} or m.get("stage") != "completed":
        raise ValueError("전처리가 완료되지 않았습니다.")
    if m.get("approved") is not False or m.get("delivery") != "review_only":
        raise ValueError("검토용 결과의 승인 상태를 확인하세요.")
    comparison = m.get("previous_stage_comparison")
    if comparison not in {"pass", "not_requested"} or (
        require_comparison and comparison != "pass"
    ):
        raise ValueError("6교시와 비교한 결과가 없습니다. --compare-previous로 다시 실행하세요.")
    required = {
        "processed.csv",
        "merged.csv",
        "merge_report.json",
        "cleaned.csv",
        "rejected_rows.csv",
        "duplicate_candidates.csv",
        "quality_report.json",
        "validation_results.csv",
        "figures/preprocessing_comparison.png",
    }
    missing = required - set(m["files"])
    if missing:
        raise ValueError(f"필수 산출물 누락 — {sorted(missing)}")
    df = pd.read_csv(folder / "processed.csv")
    if df.empty or df.shape != (m["processed_rows"], m["processed_columns"]):
        raise ValueError("실행 기록과 가공본의 크기가 다릅니다.")
    if len(df) + m["rejected_rows"] != m["input_rows"]:
        raise ValueError("입력 행 수와 가공·격리 행 수 합이 다릅니다.")
    q = read_json(folder / "quality_report.json")
    for key in (
        "status",
        "approved",
        "input_rows",
        "processed_rows",
        "processed_columns",
        "rejected_rows",
        "duplicate_candidates",
    ):
        if q[key] != m[key]:
            raise ValueError(f"품질 보고서와 실행 기록이 다릅니다 — {key}")
    if any(test.get("status") == "failed" for test in q["checks"]):
        raise ValueError("필수 검사 실패가 남아 있습니다. 7교시 품질 판정을 확인하세요.")
    return m


def latest():
    runs = [d for d in output(8).glob("preprocess_*") if d.is_dir()]
    if not runs:
        raise FileNotFoundError("먼저 run_preprocessing.py를 실행하세요.")
    return max(runs, key=lambda d: d.stat().st_mtime_ns)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    choice = p.add_mutually_exclusive_group()
    choice.add_argument(
        "--evidence-only", action="store_true", help="실패 기록의 무결성도 별도로 확인합니다."
    )
    choice.add_argument(
        "--require-comparison", action="store_true", help="6교시 결과와의 비교 통과를 요구합니다."
    )
    args = p.parse_args()
    try:
        folder = args.folder or latest()
        print("검증 대상", folder.name)
        m = verify(
            folder, evidence_only=args.evidence_only, require_comparison=args.require_comparison
        )
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("검증 중단 —", exc)
        raise SystemExit(1)
    if m["status"] == "failed":
        print("실패 증빙의 무결성만 확인했습니다. 전처리 실패 —", m.get("error"))
    else:
        print(
            "검증 완료 ·",
            m["status"],
            "· 파일",
            len(m["files"]),
            "개 · 6교시 비교",
            m["previous_stage_comparison"],
        )
        print("승인 전 검토용 결과입니다.")


if __name__ == "__main__":
    main()

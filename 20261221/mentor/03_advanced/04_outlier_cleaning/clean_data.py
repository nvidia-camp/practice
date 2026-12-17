"""38p · 주 프로젝트 정제(원천 보존, 격리 및 중복 후보 기록)."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


from common.config import ROOT, save_csv, write_json

sys.path.insert(0, str(ROOT / "03_missing_duplicate"))
from quarantine import clean_rows
from detect_duplicates import duplicates


def clean_project(ctx, out):
    # 3교시에서 연습한 격리 함수를 재사용합니다. 원천 ID를 유지하므로 나중에 제외 사유를 추적할 수 있습니다.
    # 동일값 후보는 검토용 사본입니다. clean에 다시 합치면 같은 관측을 두 번 세게 됩니다.
    clean, rejected = clean_rows(ctx.raw, ctx.schema)
    candidates = duplicates(clean, ctx.schema["required"])
    save_csv(clean, out / "cleaned.csv")
    save_csv(rejected, out / "rejected_rows.csv")
    save_csv(candidates, out / "duplicate_candidates.csv")
    write_json(
        out / "cleaning_summary.json",
        {
            **ctx.evidence(),
            "input": len(ctx.raw),
            "cleaned": len(clean),
            "rejected": len(rejected),
            "duplicate_candidates": len(candidates),
            "duplicate_excess": int(clean.duplicated(subset=ctx.schema["required"]).sum()),
        },
    )
    return clean, rejected, candidates

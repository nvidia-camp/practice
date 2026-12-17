"""저장된 실제 API 응답에서 CSV 미리보기 생성. 원천은 변경하지 않습니다."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import argparse, importlib
from pathlib import Path
from common.support import (
    ROOT,
    API_OUTPUT as OUTPUT,
    read_json,
    digest,
    run_folder,
    write_csv,
    safe_relative,
)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", choices=["weather", "usgs"])
    a = p.parse_args()
    pointer = OUTPUT / "individual" / f"latest_{a.source}.json"
    if not pointer.exists():
        p.error("먼저 API 실습을 실행하세요.")
    info = read_json(pointer)
    folder = safe_relative(ROOT, info["folder"])
    row = read_json(folder / "collection_record.json")
    if row["status"] not in ("success", "empty") or not row.get("raw_path"):
        p.error("검증된 실제 응답이 없습니다. 204/실패는 미리보기를 만들지 않습니다.")
    raw = safe_relative(folder, row["raw_path"])
    if digest(raw.read_bytes()) != row["sha256"]:
        p.error("원천 해시 불일치")
    mod = importlib.import_module(
        {"weather": "03_api_collection.03_weather", "usgs": "03_api_collection.03_api_collection"}[
            a.source
        ]
    )
    cols, rows = mod.parse(read_json(raw))
    dest = run_folder(OUTPUT, "preview_") / (a.source + "_preview.csv")
    write_csv(dest, cols, rows)
    print(dest, len(rows))


if __name__ == "__main__":
    main()

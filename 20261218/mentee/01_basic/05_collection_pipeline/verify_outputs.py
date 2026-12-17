"""실습 결과의 파일 존재, 경로, SHA-256, 상태 계약 검증. 문서 내용은 별도 검토."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
from pathlib import Path
import argparse, json
from common.support import ROOT, PIPELINE_OUTPUT as OUTPUT, read_json, digest, safe_relative


def verify(folder):
    rows = read_json(folder / "collection_manifest.json")
    errors = []
    if sorted(r.get("source") for r in rows) not in (
        ["iris", "usgs", "weather", "web"],
        ["file", "usgs", "weather", "web"],
    ):
        errors.append("source list mismatch")
    for r in rows:
        s = r.get("status")
        raw = r.get("raw_path")
        name = r.get("source")
        if s not in ("success", "empty", "failed", "not_run"):
            errors.append(f"{name}: invalid status")
        if s == "success" and not raw:
            errors.append(f"{name}: missing raw path")
        if raw:
            try:
                p = safe_relative(folder, raw)
                if digest(p.read_bytes()) != r.get("sha256"):
                    errors.append(f"{name}: hash mismatch")
            except (OSError, ValueError):
                errors.append(f"{name}: raw missing/invalid")
        if s in ("success", "empty") and (type(r.get("count")) is not int or r["count"] < 0):
            errors.append(f"{name}: invalid count")
        if r.get("preview_path"):
            try:
                if not safe_relative(folder, r["preview_path"]).is_file():
                    errors.append(f"{name}: preview missing")
            except ValueError:
                errors.append(f"{name}: preview path invalid")
        print(name, s, r.get("count"), raw or "-", r.get("error_type", ""))
    # 0건과 미확인을 구별하고 완료 표시가 실제 기록과 일치하는지 확인합니다.
    for row in rows:
        status = row.get("status")
        if status in ("not_run", "failed") and row.get("count") is not None:
            errors.append(f"{row.get('source')}: unknown count must be null")
        if status == "empty" and row.get("count") != 0:
            errors.append(f"{row.get('source')}: empty count must be zero")
    # 정상 미수집과 성공/실패를 동일한 값으로 치환하지 않습니다.
    print("구조/무결성:", "PASS" if not errors else "FAIL", errors)
    print("실제 API 수집 여부와 문서 품질은 위 상태 및 계획서로 별도 판정합니다.")
    return errors


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", nargs="?", type=Path)
    a = p.parse_args()
    runs = sorted(OUTPUT.glob("collection_*"), key=lambda f: f.stat().st_mtime)
    if not a.folder and not runs:
        p.error("먼저 run_collection.py 실행")
    folder = a.folder.resolve() if a.folder else runs[-1]
    return int(bool(verify(folder)))


if __name__ == "__main__":
    raise SystemExit(main())

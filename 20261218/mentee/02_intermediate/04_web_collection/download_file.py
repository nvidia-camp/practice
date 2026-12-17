"""실습 04 확장 · UCI Iris 공식 ZIP 다운로드 및 원본 보존."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import argparse, io, zipfile, requests
from common.support import ROOT, run_folder, write_bytes, write_json, digest, utc

URL = "https://archive.ics.uci.edu/static/public/53/iris.zip"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--approved", action="store_true")
    a = p.parse_args()
    if not a.approved:
        p.error("출처 이용조건 검토 후 --approved 필요")
    folder = run_folder(ROOT / "data/raw/files", "iris_zip_")
    row = {"source_url": URL, "status": "failed", "mode": "live", "started_at": utc()}
    try:
        # 제공 예제 · 파일 요청 (관찰용)
        # 파일을 받아올 때만 경로 이동을 허용합니다. 연결 5초, 읽기 20초로 지정하고 ZIP 원본을 확인합니다.
        options = {"timeout": (5, 20), "allow_redirects": True}
        r = requests.get(URL, **options)
        r.raise_for_status()
        b = r.content
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            if z.testzip() is not None:
                raise ValueError("Invalid ZIP")
            names = z.namelist()
        # 압축을 자동 해제하지 않고 원본 ZIP을 보존합니다.
        raw = folder / "iris.zip"
        write_bytes(raw, b)
        row.update(
            status="success",
            raw_path=raw.name,
            sha256=digest(b),
            bytes=len(b),
            entries=names,
            acquired_at=utc(),
        )
    except (requests.RequestException, OSError, ValueError, zipfile.BadZipFile) as exc:
        row["error_type"] = type(exc).__name__
    row["finished_at"] = utc()
    write_json(folder / "download_manifest.json", row)
    print(row["status"], folder)
    return int(row["status"] == "failed")


if __name__ == "__main__":
    raise SystemExit(main())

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
        # 해설 20261218-A-04-04 · 파일 응답을 받아 ZIP 검사에 넘기기 [선택]
        # 1. 서버가 파일을 다른 내려받기 경로로 안내할 수 있어 이 파일 요청에서는 리디렉션을 허용합니다. 일반 API의 설정과 다릅니다.
        # 2. timeout=(5, 20)은 연결 대기와 읽기 대기를 각각 제한합니다. 응답 객체를 유지해야 raise_for_status로 HTTP 오류를 구분합니다.
        # 3. content는 바이너리 원본입니다. text로 변환하면 손상될 수 있어 BytesIO에 넣어 ZIP을 검사하고 압축을 풀지 않은 채 보존합니다.
        # 확인 · 모의 검사에서 원천 바이트와 해시가 보존되는지 확인합니다. 잘못된 ZIP은 실패로 기록되어야 합니다.
        # BEGIN 20261218-A-04-04
        r = requests.get(URL, timeout=(5, 20), allow_redirects=True)
        # END 20261218-A-04-04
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
    from common.progress import require

    require("20261218-A-04-04")
    raise SystemExit(main())

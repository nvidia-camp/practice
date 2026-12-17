"""브라우저에서 승인 후 저장한 실제 USGS HTML을 등록합니다. 원본 수집일은 사용자 입력."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import argparse
from datetime import datetime
from pathlib import Path
from common.support import ROOT, write_bytes, write_json, digest
from bs4 import BeautifulSoup


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument(
        "--acquired-at",
        required=True,
        help="실제 저장 시각 ISO 8601, 예: 2026-12-18T10:00:00+09:00",
    )
    p.add_argument("--approved", action="store_true")
    a = p.parse_args()
    if not a.approved:
        p.error("출처 검토서에서 허용 조건을 확인한 뒤 --approved를 지정하세요.")
    stamp = datetime.fromisoformat(a.acquired_at.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        p.error("시간대 포함 필요")
    b = a.file.read_bytes()
    soup = BeautifulSoup(b, "html.parser")
    if not soup.select_one("h1") or not soup.find("html"):
        p.error("실제 HTML 문서가 아닙니다.")
    path = ROOT / "data/raw/web/usgs_api_docs.html"
    meta_path = path.with_suffix(".source.json")
    if path.exists() or meta_path.exists():
        p.error("기존 원천이 있습니다. 백업한 후 새로 등록하세요.")
    write_bytes(path, b)
    write_json(
        meta_path,
        {
            "source_url": "https://earthquake.usgs.gov/fdsnws/event/1/",
            "acquired_at": stamp.isoformat(),
            "sha256": digest(b),
            "approved": True,
            "review_ref": "reports/source_review.md",
            "license": "USGS attribution and reviewed usage terms",
            "mode": "browser_saved",
        },
    )
    print("등록 완료:", path)


if __name__ == "__main__":
    main()

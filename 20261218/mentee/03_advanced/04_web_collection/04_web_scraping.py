"""실습 04 · 실제 HTML의 제목과 링크 추출 (강의 48~57쪽)."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from common.support import (
    ROOT,
    WEB_OUTPUT as OUTPUT,
    copy_sample,
    digest,
    utc,
    write_bytes,
    write_json,
    read_json,
    run_folder,
    safe_relative,
)
import argparse

USGS_URL = "https://earthquake.usgs.gov/fdsnws/event/1/"


def source_html(choice, html_id=None):
    if choice == "own":
        from common.own_data import load_own

        path, meta = load_own(html_id or "")
        if meta["format"] != "html":
            raise ValueError("등록한 HTML ID를 지정하세요.")
        return path, {
            "source_url": meta["source_url"],
            "sha256": meta["sha256"],
            "mode": "registered_file",
            "license": meta["license"],
            "source_acquired_at": meta["acquired_at"],
            "dataset_id": meta["dataset_id"],
        }

    if choice == "provided":
        path, meta = copy_sample("html", ROOT / "data/raw/web/nginx_index.html")
        return path, {
            "source_url": meta["source_url"],
            "sha256": meta["sha256"],
            "mode": "provided_file",
            "license": meta["license"],
            "provenance": meta["provenance"],
            "source_acquired_at": None,
        }
    path = ROOT / "data/raw/web/usgs_api_docs.html"
    meta = read_json(path.with_suffix(".source.json"))
    if (
        meta.get("approved") is not True
        or not meta.get("acquired_at")
        or meta.get("source_url") != USGS_URL
        or digest(path.read_bytes()) != meta.get("sha256")
    ):
        raise ValueError("승인된 원천 HTML과 출처 메타데이터가 필요합니다.")
    return path, {
        "source_url": meta["source_url"],
        "sha256": meta["sha256"],
        "mode": "snapshot_html",
        "license": meta.get("license"),
        "source_acquired_at": meta["acquired_at"],
    }


def extract(content, base_url):
    soup = BeautifulSoup(content, "html.parser")
    # TODO 20261218-A-04-01 · 본문에서 첫 번째 제목 요소 찾기 [필수]
    # 1. soup는 이미 HTML을 해석한 객체입니다. CSS 선택자로 문서에서 처음 등장하는 h1 요소 한 개를 찾으세요.
    # 2. 요소 자체를 heading에 저장하세요. 제목이 없으면 None이 되도록 합니다. 문서의 title 태그와 구별하세요.
    # 3. 아래 제공 코드가 텍스트로 바꾸므로 여기서 문자열로 바꾸거나 반환하지 마세요.
    # 확인 · 제공 HTML의 첫 제목은 Welcome to nginx!입니다. h1이 없는 문서에서는 제목 값이 없더라도 링크 처리를 계속해야 합니다.
    # BEGIN 20261218-A-04-01
    raise NotImplementedError("20261218-A-04-01 · 본문에서 첫 번째 제목 요소 찾기")
    # END 20261218-A-04-01
    # TODO 20261218-A-04-02 · 주소가 있는 링크를 문서 순서대로 추출하기 [필수]
    # 1. soup에서 href 속성이 있는 a 요소만 찾으세요. 문서 순서대로 앞에서 최대 다섯 개를 처리합니다.
    # 2. 요소마다 공백을 정리한 표시 문구를 text, 원본 href 속성값을 href로 하는 사전 하나를 만드세요.
    # 3. 사전들을 links 목록에 담으세요. 항목이 없으면 빈 목록을 유지하고 상대 주소는 이 단계에서 바꾸지 않습니다.
    # 확인 · 제공 문서는 링크 2개입니다. 주소 없는 a는 제외하고, 6개가 모두 유효하면 처음 5개만 남겨야 합니다.
    # BEGIN 20261218-A-04-02
    raise NotImplementedError("20261218-A-04-02 · 주소가 있는 링크를 문서 순서대로 추출하기")
    # END 20261218-A-04-02
    result = {"heading": heading.get_text(" ", strip=True) if heading else None, "links": links}
    # TODO 20261218-A-04-03 · 상대 링크와 문서 요약 필드 추가하기 [필수]
    # 1. 기존 links의 각 항목에 base_url과 원래 href를 결합한 absolute_url을 추가하세요. 원래 href는 유지합니다.
    # 2. result의 title에 문서 제목의 공백을 정리한 문자열을 넣고 title 요소가 없으면 None을 넣으세요.
    # 3. 첫 p 요소부터 최대 세 개의 본문을 정리해 문자열 목록으로 result의 paragraphs에 담으세요. 아래 반환문을 사용합니다.
    # 확인 · 상대 경로와 완전한 주소가 섞여도 원본과 결합 결과가 함께 남아야 합니다. 문단이 없으면 빈 목록입니다.
    # BEGIN 20261218-A-04-03
    raise NotImplementedError("20261218-A-04-03 · 상대 링크와 문서 요약 필드 추가하기")
    # END 20261218-A-04-03
    return result


def collect_web(run_dir, choice="provided", html_id=None):
    row = {
        "source": "web",
        "mode": {
            "provided": "provided_file",
            "usgs": "snapshot_html",
            "own": "registered_file",
        }.get(choice, "unknown"),
        "started_at": utc(),
        "status": "failed",
        "count": None,
    }
    try:
        src, meta = source_html(choice, html_id)
        content = src.read_bytes()
        row.update(meta)
        raw = run_dir / "raw" / "web_raw.html"
        write_bytes(raw, content)
        row.update(raw_path=raw.relative_to(run_dir).as_posix(), bytes=len(content))
        result = extract(content, meta["source_url"])
        dest = run_dir / "extracted.json"
        write_json(dest, result)
        row.update(
            status="success" if result["heading"] else "empty",
            count=1 if result["heading"] else 0,
            links_count=len(result["links"]),
            preview_path=dest.relative_to(run_dir).as_posix(),
        )
        print(result)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        row.update(status="failed", error_type=type(exc).__name__)
    row["finished_at"] = utc()
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--html", choices=["provided", "usgs", "own"], default="provided")
    p.add_argument("--html-id")
    args = p.parse_args()
    folder = run_folder(OUTPUT, "web_")
    row = collect_web(folder, args.html, args.html_id)
    write_json(folder / "collection_record.json", row)
    print(row["status"], folder)
    return int(row["status"] == "failed")


if __name__ == "__main__":
    from common.progress import require

    require("20261218-A-04-01", "20261218-A-04-02", "20261218-A-04-03")
    raise SystemExit(main())

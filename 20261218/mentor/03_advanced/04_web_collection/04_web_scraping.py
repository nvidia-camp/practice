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
    # 로컬 원천을 HTML 트리로 변환합니다. 아래의 선택자는 네트워크를 다시 방문하지 않습니다.
    soup = BeautifulSoup(content, "html.parser")
    # 해설 20261218-A-04-01 · 본문에서 첫 번째 제목 요소 찾기 [필수]
    # 1. BeautifulSoup의 select_one은 첫 일치 요소를 주고 일치하지 않으면 None을 줍니다. 목록에서 첫 항목을 강제로 꺼낼 필요가 없습니다.
    # 2. title은 브라우저 탭의 제목이고 h1은 본문의 대표 제목입니다. 이 실습에서는 본문을 기준으로 기록합니다.
    # 3. 아래에서 요소가 있을 때만 get_text를 호출합니다. 앞에서 문자열로 바꾸면 같은 메서드를 다시 호출할 수 없습니다.
    # 확인 · 제공 HTML의 첫 제목은 Welcome to nginx!입니다. h1이 없는 문서에서는 제목 값이 없더라도 링크 처리를 계속해야 합니다.
    # BEGIN 20261218-A-04-01
    heading = soup.select_one("h1")
    # END 20261218-A-04-01
    # 해설 20261218-A-04-02 · 주소가 있는 링크를 문서 순서대로 추출하기 [필수]
    # 1. CSS의 a[href]는 주소 속성을 가진 링크만 고릅니다. 선택한 뒤 앞 5개로 제한해야 주소가 없는 요소가 자리를 차지하지 않습니다.
    # 2. get_text의 구분자 공백은 중첩 태그 사이의 단어가 붙지 않게 합니다. strip=True로 각 텍스트 양쪽의 공백을 제거합니다.
    # 3. 표시 문구와 원천 주소는 용도가 다릅니다. 두 값을 분리하면 주소 정규화 후에도 원본과 비교할 수 있습니다.
    # 확인 · 제공 문서는 링크 2개입니다. 주소 없는 a는 제외하고, 6개가 모두 유효하면 처음 5개만 남겨야 합니다.
    # BEGIN 20261218-A-04-02
    links = [
        {"text": a.get_text(" ", strip=True), "href": a.get("href")}
        for a in soup.select("a[href]")[:5]
    ]
    # END 20261218-A-04-02
    result = {"heading": heading.get_text(" ", strip=True) if heading else None, "links": links}
    # 해설 20261218-A-04-03 · 상대 링크와 문서 요약 필드 추가하기 [필수]
    # 1. urljoin은 기준 URL을 이용해 상대 경로를 해석합니다. 문자열을 직접 이어 붙이면 상위 경로와 절대 주소 처리에 오류가 생깁니다.
    # 2. result는 links 목록을 참조합니다. 각 사전에 새 필드를 추가하면 기존 href를 지우지 않고 같은 결과에 반영됩니다.
    # 3. 제목이 없는 경우를 분기하고 문단은 앞 세 개만 남깁니다. 링크 정리는 네트워크 요청 없이 문서 안에서 이루어집니다.
    # 확인 · 상대 경로와 완전한 주소가 섞여도 원본과 결합 결과가 함께 남아야 합니다. 문단이 없으면 빈 목록입니다.
    # BEGIN 20261218-A-04-03
    for link in links:
        link["absolute_url"] = urljoin(base_url, link["href"])
    result["title"] = soup.title.get_text(" ", strip=True) if soup.title else None
    result["paragraphs"] = [p.get_text(" ", strip=True) for p in soup.select("p")[:3]]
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

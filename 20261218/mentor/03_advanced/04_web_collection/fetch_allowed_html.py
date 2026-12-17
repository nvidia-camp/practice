"""선택 확장 · 승인된 USGS 범위에서만 최대 2개 실제 페이지 수집."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import argparse, time
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
from common.support import (
    ROOT,
    WEB_OUTPUT as OUTPUT,
    run_folder,
    write_bytes,
    write_json,
    digest,
    utc,
)

SEED = "https://earthquake.usgs.gov/fdsnws/event/1/"
AGENT = "ClassDataCollection/1.0"


def allowed_candidates(body, base):
    soup = BeautifulSoup(body, "html.parser")
    urls = []
    for a in soup.select("a[href]"):
        # 해설 20261218-A-04-05 · 웹 수집 후보의 주소를 정규화하기 [선택]
        # 1. urljoin으로 상대 경로를 먼저 해석하면 urlsplit에서 실제 도메인과 경로를 검사할 수 있습니다. split만 하면 상대 주소에 호스트가 없습니다.
        # 2. urlunsplit으로 주소를 재조합하며 query와 fragment를 비웁니다. 이 실습에서는 문서 경로 단위로만 후보를 수집합니다.
        # 3. 질의가 다른 자료를 가리키는 사이트에서는 같은 규칙을 그대로 쓰면 안 됩니다. 실제 방문은 이후 허용 범위와 접근 조건 확인을 거칩니다.
        # 확인 · 같은 경로에 질의나 # 표시만 다른 두 링크는 후보 하나로 남습니다. 다른 도메인과 시작 페이지는 제외해야 합니다.
        # BEGIN 20261218-A-04-05
        parsed = urlsplit(urljoin(base, a["href"]))
        url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))
        # END 20261218-A-04-05
        if (
            parsed.scheme == "https"
            and parsed.netloc == "earthquake.usgs.gov"
            and parsed.path.startswith("/fdsnws/event/1/")
            and parsed.path.endswith("/")
            and url not in urls
            and url != base
        ):
            urls.append(url)
    return urls


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--approved", action="store_true")
    p.add_argument("--pages", type=int, choices=[1, 2], default=1)
    p.add_argument("--min-delay", type=float, default=2)
    a = p.parse_args()
    if not a.approved:
        p.error("출처·약관·robots·링크 범위 검토 전 자동 수집 금지")
    if a.min_delay < 1:
        p.error("최소 1초 이상")
    run = run_folder(OUTPUT, "crawl_")
    records = []
    headers = {"User-Agent": AGENT}
    try:
        robots = requests.get(
            "https://earthquake.usgs.gov/robots.txt",
            headers=headers,
            timeout=(5, 20),
            allow_redirects=False,
        )
        if robots.status_code != 200:
            raise ValueError("robots policy unavailable")
        rp = RobotFileParser()
        rp.parse(robots.text.splitlines())
        delay = max(a.min_delay, rp.crawl_delay(AGENT) or rp.crawl_delay("*") or 1)
        queue = [SEED]
        visited = set()
        while queue and len(records) < a.pages:
            url = queue.pop(0)
            if url in visited:
                continue
            visited.add(url)
            row = {"source_url": url, "status": "failed", "mode": "live", "started_at": utc()}
            try:
                if not rp.can_fetch(AGENT, url):
                    raise ValueError("RobotsDenied")
                time.sleep(delay)
                r = requests.get(url, headers=headers, timeout=(5, 20), allow_redirects=False)
                row["http_status"] = r.status_code
                r.raise_for_status()
                if r.status_code != 200 or "html" not in r.headers.get("Content-Type", "").lower():
                    raise ValueError("Expected HTML")
                content = r.content
                dest = run / f"page_{len(records) + 1:02d}.html"
                write_bytes(dest, content)
                row.update(
                    status="success", raw_path=dest.name, sha256=digest(content), acquired_at=utc()
                )
                queue.extend(
                    u
                    for u in allowed_candidates(content, url)
                    if u not in visited and u not in queue
                )
                if url == SEED:
                    # 웹 추출 실습에서 사용할 USGS 원천 등록(이미 존재하면 유지)
                    target = ROOT / "data/raw/web/usgs_api_docs.html"
                    meta = target.with_suffix(".source.json")
                    if not target.exists() and not meta.exists():
                        write_bytes(target, content)
                        write_json(
                            meta,
                            {
                                "source_url": SEED,
                                "sha256": digest(content),
                                "acquired_at": row["acquired_at"],
                                "approved": True,
                                "review_ref": "reports/source_review.md",
                                "license": "reviewed USGS terms",
                            },
                        )
            except (requests.RequestException, OSError, ValueError) as exc:
                row["error_type"] = type(exc).__name__
            row["finished_at"] = utc()
            records.append(row)
    except (requests.RequestException, OSError, ValueError) as exc:
        records.append(
            {
                "source_url": SEED,
                "status": "failed",
                "mode": "live",
                "error_type": type(exc).__name__,
                "finished_at": utc(),
            }
        )
    write_json(run / "crawl_manifest.json", records)
    print(run, [r["status"] for r in records])
    return int(not records or any(r["status"] == "failed" for r in records))


if __name__ == "__main__":
    from common.progress import require

    require("20261218-A-04-05")
    raise SystemExit(main())

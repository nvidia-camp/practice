"""실습 03 확장 · NYC 311 SODA 2.x Pagination. 최대 2페이지, 페이지마다 원본 보존."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import argparse, time
import requests
from common.config import SPECS, TIMEOUT
from common.api_core import collect_api
from common.support import (
    ROOT,
    API_OUTPUT as OUTPUT,
    run_folder,
    write_json,
    write_csv,
    read_json,
    publish_latest,
)

NAME = "soda"


def fetch(url, params, headers):
    return requests.get(
        url, params=params, headers=headers, timeout=TIMEOUT, allow_redirects=False
    )


def parse(data):
    if not isinstance(data, list):
        raise ValueError("Expected list")
    cols = ["unique_key", "created_date", "complaint_type", "agency", "borough"]
    return cols, [[r.get(k) for k in cols] for r in data]


def page_params(base, page, size):
    # TODO 20261218-A-03-07 · 페이지별 조회 조건을 독립적으로 만들기 [선택]
    # 1. base는 공통 조회 사전입니다. page는 0부터 세는 페이지 번호, size는 한 번에 받을 최대 행 수입니다.
    # 2. 기존 조건을 복사해 새 사전을 만들고 $limit에는 요청 행 수, $offset에는 앞 페이지에서 이미 지난 행 수를 지정하세요.
    # 3. 새 사전을 반환하세요. 원본 base와 정렬·필터 조건은 그대로 보존합니다.
    # 확인 · size가 10이면 page가 0일 때 offset은 0, 1일 때 10, 2일 때 20입니다. 호출 뒤에도 base의 값이 같아야 합니다.
    # BEGIN 20261218-A-03-07
    raise NotImplementedError("20261218-A-03-07 · 페이지별 조회 조건을 독립적으로 만들기")
    # END 20261218-A-03-07


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=["live", "offline"], default="live")
    a = p.parse_args()
    folder = run_folder(ROOT / "data/raw/api", "soda_")
    records = []
    seen = set()
    combined = []
    base = SPECS[NAME]
    for page in range(2):
        params = page_params(base["params"], page, 10)
        spec = dict(base, params=params, file=f"nyc311_page_{page + 1:02d}.json")
        row = collect_api(NAME, folder, a.mode, fetch, parse, spec=spec, preview=False)
        records.append(row)
        if row["status"] not in ("success", "empty"):
            break
        if row.get("raw_path"):
            _, rows = parse(read_json(folder / row["raw_path"]))
            for r in rows:
                # TODO 20261218-A-03-08 · 페이지 경계에서 중복된 미리보기 행 제거하기 [선택]
                # 1. 현재 행 r의 첫 번째 열은 unique_key입니다. seen은 앞 페이지까지 확인한 키의 집합, combined는 미리보기 행 목록입니다.
                # 2. 키를 처음 봤을 때만 seen에 등록하고 같은 조건 안에서 현재 행 전체를 combined 끝에 추가하세요.
                # 3. 이미 본 키는 건너뛰세요. 두 컨테이너를 반복문 안에서 초기화하거나 원천 JSON을 수정하지 마세요.
                # 확인 · 첫 페이지가 10건이고 다음 2건 중 한 키가 겹치면 원천 12건과 미리보기 11행이 남습니다. 첫 등장 순서를 유지하세요.
                # BEGIN 20261218-A-03-08
                raise NotImplementedError("20261218-A-03-08 · 페이지 경계에서 중복된 미리보기 행 제거하기")
                # END 20261218-A-03-08
        if row["count"] < 10:
            break
        time.sleep(1)
    write_json(folder / "pages_manifest.json", records)
    if combined:
        write_csv(
            folder / "nyc311_preview.csv",
            ["unique_key", "created_date", "complaint_type", "agency", "borough"],
            combined,
        )
    status = (
        "failed"
        if any(r["status"] == "failed" for r in records)
        else "not_run"
        if all(r["status"] == "not_run" for r in records)
        else "success"
        if combined
        else "empty"
    )
    print(
        "페이지별 실행 상태:",
        [r["status"] for r in records],
        "유일 행:",
        len(combined),
        "종합:",
        status,
        folder,
    )
    return int(status == "failed")


if __name__ == "__main__":
    from common.progress import require

    require("20261218-A-03-07", "20261218-A-03-08")
    raise SystemExit(main())

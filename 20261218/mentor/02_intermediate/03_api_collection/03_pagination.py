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
    # 해설 20261218-I-03-06 · 페이지별 조회 조건을 독립적으로 만들기 [선택]
    # 1. 같은 설정을 여러 요청이 공유합니다. dict로 새 사전을 만들면 한 페이지의 변경이 다음 실습에 남지 않습니다.
    # 2. $limit은 페이지 크기, $offset은 건너뛸 행 수입니다. 페이지 번호에 크기를 곱하면 첫 페이지부터 시작 위치가 결정됩니다.
    # 3. 기존 정렬 조건을 유지합니다. 순서가 달라지면 페이지 경계에서 같은 행을 다시 받거나 일부 행을 놓칠 수 있습니다.
    # 확인 · size가 10이면 page가 0일 때 offset은 0, 1일 때 10, 2일 때 20입니다. 호출 뒤에도 base의 값이 같아야 합니다.
    # BEGIN 20261218-I-03-06
    return dict(base, **{"$limit": size, "$offset": page * size})
    # END 20261218-I-03-06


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
                # 해설 20261218-I-03-07 · 페이지 경계에서 중복된 미리보기 행 제거하기 [선택]
                # 1. SODA 응답을 행으로 바꿀 때 unique_key를 첫 열에 배치했습니다. 행 전체가 달라도 같은 키이면 한 건으로 봅니다.
                # 2. set은 키 존재 여부를 빠르게 검사하고 list는 첫 등장 순서를 보존합니다. 두 자료구조를 페이지 반복 바깥에서 만듭니다.
                # 3. 중복 제거는 미리보기에만 적용합니다. 페이지별 원본을 남겨야 수집 건수와 미리보기 건수가 다른 이유를 재검토할 수 있습니다.
                # 확인 · 첫 페이지가 10건이고 다음 2건 중 한 키가 겹치면 원천 12건과 미리보기 11행이 남습니다. 첫 등장 순서를 유지하세요.
                # BEGIN 20261218-I-03-07
                if r[0] not in seen:
                    seen.add(r[0])
                    combined.append(r)
                # END 20261218-I-03-07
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

    require("20261218-I-03-06", "20261218-I-03-07")
    raise SystemExit(main())

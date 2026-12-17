"""API 공통 처리. HTTP 원본과 파생 파일, 검증 결과를 분리합니다."""

import json, time
import requests
from common.support import (
    DATASET,
    ROOT,
    API_OUTPUT as OUTPUT,
    utc,
    digest,
    write_bytes,
    write_csv,
    write_json,
    read_json,
    run_folder,
    publish_latest,
    safe_relative,
)
from common.config import SPECS, TIMEOUT, headers_for


def snapshot_response(name, spec):
    base = DATASET / "02_semi_structured/api_snapshots" / name
    info = read_json(base / "latest.json")
    folder = safe_relative(base, info["folder"])
    meta = read_json(folder / "snapshot.json")
    # 원천 URL과 요청 파라미터까지 맞아야 같은 실습의 Snapshot입니다.
    if (
        meta.get("status") not in ("success", "empty")
        or meta.get("source_url") != spec["url"]
        or meta.get("params") != spec["params"]
        or not meta.get("acquired_at")
        or meta.get("source_mode") != "live"
    ):
        raise ValueError("Unverified snapshot metadata")
    content = b""
    if meta.get("raw_file"):
        content = safe_relative(folder, meta["raw_file"]).read_bytes()
        if digest(content) != meta.get("sha256"):
            raise ValueError("Snapshot hash mismatch")
    elif not (name == "usgs" and meta.get("http_status") == 204):
        raise ValueError("Missing snapshot body")
    return meta, content


def collect_api(name, run_dir, mode, fetch, parse, *, spec=None, preview=False):
    spec = spec or SPECS[name]
    row = {
        "source": name,
        "mode": mode,
        "source_url": spec["url"],
        "params": dict(spec["params"]),
        "license": spec["license"],
        "target": spec.get("target"),
        "started_at": utc(),
        "status": "failed",
        "count": None,
    }
    try:
        if mode == "offline":
            row.update(status="not_run", error_type="OfflineNoRequest")
            return row
        if mode == "snapshot":
            meta, content = snapshot_response(name, spec)
            row.update(
                http_status=meta["http_status"],
                content_type=meta.get("content_type", ""),
                source_acquired_at=meta["acquired_at"],
            )
        elif mode == "live":
            response = fetch(spec["url"], spec["params"], headers_for(name))
            row.update(
                http_status=response.status_code,
                content_type=response.headers.get("Content-Type", ""),
            )
            response.raise_for_status()
            content = response.content
            row["source_acquired_at"] = utc()
        else:
            raise ValueError("Unknown API mode")
        if row["http_status"] == 204 and name == "usgs":
            row.update(status="empty", count=0)
            return row
        if row["http_status"] != 200:
            raise ValueError("Unexpected HTTP status")
        # 200 응답은 원본 그대로 보존하고, 이후 스키마 검사를 수행합니다.
        raw = run_dir / "raw" / spec["file"]
        write_bytes(raw, content)
        row.update(
            raw_path=raw.relative_to(run_dir).as_posix(),
            sha256=digest(content),
            bytes=len(content),
        )
        if "json" not in row["content_type"].lower():
            raise ValueError("Unexpected Content-Type")
        payload = json.loads(content)
        # 열 이름과 행 목록을 분리해 받습니다. 원천을 먼저 저장하므로 파싱에 실패해도 원인을 다시 살펴볼 수 있습니다.
        columns, records = parse(payload)
        if not isinstance(records, list):
            raise ValueError("Parser output must be list")
        row.update(
            count=len(records),
            status="success" if records else "empty",
            missing_cells=sum(v is None or v == "" for r in records for v in r),
            duplicate_rows=len(records)
            - len({json.dumps(r, ensure_ascii=False, sort_keys=True) for r in records}),
        )
        if preview:
            out = run_dir / "preview" / (name + "_preview.csv")
            write_csv(out, columns, records)
            row["preview_path"] = out.relative_to(run_dir).as_posix()
        for r in records[:3]:
            print(name, r)
    except (
        requests.RequestException,
        OSError,
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
    ) as exc:
        # 비밀 헤더와 전체 응답 원문은 로그에 출력하지 않습니다.
        row.update(status="failed", error_type=type(exc).__name__, count=None)
    finally:
        row["finished_at"] = utc()
    return row


def individual(name, mode, fetch, parse, *, spec=None, preview=False):
    folder = run_folder(ROOT / "data/raw/api", name + "_")
    row = collect_api(name, folder, mode, fetch, parse, spec=spec, preview=preview)
    write_json(folder / "collection_record.json", row)
    publish_latest(name, folder, row)
    return row

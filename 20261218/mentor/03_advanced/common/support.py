"""공통 경로·원천 보존·Manifest 보조 기능(제공 코드)."""

from pathlib import Path
from datetime import datetime, timezone
import argparse, csv, hashlib, json, shutil, tempfile

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT.parents[1] / "semester_02_datasets"
EXPLORE_OUTPUT = ROOT / "02_data_exploration" / "outputs"
API_OUTPUT = ROOT / "03_api_collection" / "outputs"
WEB_OUTPUT = ROOT / "04_web_collection" / "outputs"
PIPELINE_OUTPUT = ROOT / "05_collection_pipeline" / "outputs"
OUTPUT = API_OUTPUT  # 개별 API 최신 결과 포인터
REPORTS = ROOT / "reports"


def utc():
    return datetime.now(timezone.utc).isoformat()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def write_bytes(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    # xb: 이미 존재하는 원천 파일은 덮어쓰지 않습니다.
    with path.open("xb") as f:
        f.write(content)


def write_json(path, data):
    write_bytes(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def write_csv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_folder(base=OUTPUT, prefix="collection_"):
    base.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=base))


def sample_catalog():
    if not DATASET.is_dir():
        raise FileNotFoundError(
            "공통 semester_02_datasets 폴더를 mentee/mentor와 같은 상위 폴더에 두세요."
        )
    return read_json(DATASET / "metadata/source_manifest.json")


def sample(name):
    row = next(r for r in sample_catalog() if r["dataset_id"] == name)
    p = DATASET / row["local_path"]
    if digest(p.read_bytes()) != row["sha256"]:
        raise ValueError(f"원천 파일 무결성 오류: {name}")
    return p, row


def copy_sample(name, dest):
    path, meta = sample(name)
    body = path.read_bytes()
    if dest.exists():
        if digest(dest.read_bytes()) != meta["sha256"]:
            raise ValueError("기존 파일 내용이 원본과 다릅니다. 새 경로를 사용하세요.")
    else:
        write_bytes(dest, body)
    return dest, meta


def mode_parser(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument(
        "--mode",
        choices=["live", "snapshot", "offline"],
        default="live",
        help="live=실제 요청, snapshot=검증된 캡처, offline=API 요청 안 함",
    )
    return p


def publish_latest(name, folder, record):
    # 최신 실행의 경로만 갱신합니다. 원천 바이트와 기존 기록은 유지합니다.
    p = OUTPUT / "individual" / f"latest_{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        json.dumps(
            {"folder": folder.relative_to(ROOT).as_posix(), "record": "collection_record.json"},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"{name}: {record['status']} count={record.get('count')} / {folder.relative_to(ROOT)}")
    if record.get("error_type"):
        print("오류:", record["error_type"])


def safe_relative(base, rel):
    p = (base / rel).resolve()
    if not p.is_relative_to(base.resolve()):
        raise ValueError("경로 범위 오류")
    return p


def replay(name, run_dir):
    # 이전 개별 실습의 결과를 재사용합니다. 새 HTTP 호출이 아닙니다.
    pointer = OUTPUT / "individual" / f"latest_{name}.json"
    if not pointer.exists():
        return {
            "source": name,
            "mode": "reuse",
            "status": "not_run",
            "count": None,
            "error_type": "MissingIndividualRun",
            "processed_at": utc(),
        }
    try:
        info = read_json(pointer)
        old = safe_relative(ROOT, info["folder"])
        row = read_json(old / info["record"])
        if row["source"] != name:
            raise ValueError("source mismatch")
        copied = dict(row)
        copied.update(
            mode="reuse",
            source_mode=row["mode"],
            previous_run=old.relative_to(ROOT).as_posix(),
            processed_at=utc(),
        )
        for key in ("raw_path", "preview_path"):
            if not row.get(key):
                continue
            src = safe_relative(old, row[key])
            content = src.read_bytes()
            if key == "raw_path" and digest(content) != row["sha256"]:
                raise ValueError("원본 해시 불일치")
            dest = run_dir / ("raw" if key == "raw_path" else "preview") / f"{name}_{src.name}"
            write_bytes(dest, content)
            copied[key] = dest.relative_to(run_dir).as_posix()
        return copied
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {
            "source": name,
            "mode": "reuse",
            "status": "failed",
            "count": None,
            "error_type": type(exc).__name__,
            "processed_at": utc(),
        }

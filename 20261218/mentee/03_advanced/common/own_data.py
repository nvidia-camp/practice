"""직접 확보한 원천 파일을 등록하고 검사하는 공통 제공 코드.
이 모듈은 외부 요청을 하지 않습니다. 승인 여부는 사용자 확인이며 권리 검증을 대체하지 않습니다.
"""

from pathlib import Path
from datetime import datetime
from urllib.parse import urlsplit
import csv, json, re, argparse
from common.support import ROOT, digest, write_bytes, write_json, read_json, safe_relative, utc

FORMATS = {
    ".csv": "csv",
    ".json": "json",
    ".geojson": "json",
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".bmp": "image",
    ".tif": "image",
    ".tiff": "image",
    ".xlsx": "xlsx",
    ".xml": "xml",
    ".html": "html",
    ".htm": "html",
    ".pdf": "pdf",
    ".dcm": "dicom",
    ".dat": "binary",
    ".hea": "binary",
    ".atr": "binary",
    ".mp4": "video",
    ".zip": "binary",
    ".gz": "binary",
}


def own_folder(dataset_id):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,59}", dataset_id):
        raise ValueError("ID는 영문/숫자/하이픈/밑줄로 최대 60자")
    # Windows 예약 파일명도 제외합니다.
    if dataset_id.upper() in {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }:
        raise ValueError("Windows 예약 ID는 사용할 수 없습니다.")
    return ROOT / "data/raw/own" / dataset_id


def register(
    path,
    dataset_id,
    source_url,
    license_note,
    acquired_at,
    *,
    approved=False,
    fmt=None,
    encoding="utf-8-sig",
    delimiter=",",
    header=True,
    records_key=None,
):
    if not approved or not license_note.strip():
        raise ValueError("출처 검토서 작성 및 --approved 필요")
    url = urlsplit(source_url)
    if url.scheme not in ("http", "https") or not url.hostname or url.username or url.password:
        raise ValueError("공식 출처 URL 필요 (비밀값을 포함하지 마세요)")
    stamp = datetime.fromisoformat(acquired_at.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("수집 시각에 시간대 필요")
    fmt = fmt or FORMATS.get(path.suffix.lower())
    if fmt not in set(FORMATS.values()):
        raise ValueError("지원 형식을 --format으로 지정하세요.")
    if len(delimiter) != 1:
        raise ValueError("delimiter는 한 글자")
    body = path.read_bytes()
    folder = own_folder(dataset_id)
    # 원래 파일명 대신 안전한 이름으로 보존하고 원본 이름은 메타데이터에 기록합니다.
    suffix = path.suffix.lower()
    if not re.fullmatch(r"\.[a-z0-9]{1,8}", suffix):
        suffix = ".bin"
    dest = folder / ("original" + suffix)
    meta = {
        "dataset_id": dataset_id,
        "format": fmt,
        "source_url": source_url,
        "license": license_note,
        "acquired_at": stamp.isoformat(),
        "registered_at": utc(),
        "approved": True,
        "review_ref": "reports/source_review.md",
        "original_name": path.name,
        "raw_file": dest.name,
        "sha256": digest(body),
        "bytes": len(body),
        "mode": "registered_file",
        "encoding": encoding,
        "delimiter": delimiter,
        "header": header,
        "records_key": records_key,
    }
    folder.mkdir(parents=True, exist_ok=False)  # 동일 ID로 원천 덮어쓰기 금지
    write_bytes(dest, body)
    write_json(folder / "source.json", meta)
    return dest, meta


def load_own(dataset_id):
    folder = own_folder(dataset_id)
    meta = read_json(folder / "source.json")
    path = safe_relative(folder, meta["raw_file"])
    if (
        meta["dataset_id"] != dataset_id
        or meta.get("approved") is not True
        or not meta.get("source_url")
        or not meta.get("acquired_at")
        or digest(path.read_bytes()) != meta["sha256"]
    ):
        raise ValueError("직접 확보 파일 출처 또는 해시 검증 실패")
    return path, meta


def inspect_registered(path, meta):
    # 원천은 변경하지 않고 파일 형식에 맞춰 구조만 확인합니다.
    fmt = meta["format"]
    out = {
        "format": fmt,
        "bytes": path.stat().st_size,
        "count": 1,
        "count_unit": "file",
        "inspection_scope": "file_metadata",
    }
    if fmt == "csv":
        import pandas as pd

        df = pd.read_csv(
            path,
            encoding=meta["encoding"],
            sep=meta["delimiter"],
            header=0 if meta["header"] else None,
        )
        out.update(
            count=len(df),
            count_unit="row",
            columns=[str(c) for c in df.columns],
            dtypes={str(k): str(v) for k, v in df.dtypes.items()},
            missing_cells=int(df.isna().sum().sum()),
            duplicate_rows=int(df.duplicated().sum()),
            inspection_scope="parsed_table",
        )
    elif fmt == "json":
        obj = json.loads(path.read_text(encoding=meta["encoding"]))
        out["top_type"] = type(obj).__name__
        out["keys"] = list(obj)[:30] if isinstance(obj, dict) else []
        selected = obj
        key = meta.get("records_key")
        if key:
            for part in key.split("."):
                selected = selected[part]
            if not isinstance(selected, list):
                raise ValueError("records-key는 배열을 가리켜야 합니다.")
        if isinstance(selected, list):
            out.update(count=len(selected), count_unit="record")
        out["inspection_scope"] = "parsed_json"
    elif fmt == "image":
        from PIL import Image

        with Image.open(path) as img:
            rgb = img.convert("RGB")
            w, h = rgb.size
            out.update(
                width=w,
                height=h,
                original_mode=img.mode,
                channels=len(rgb.getbands()),
                center_rgb=list(rgb.getpixel((w // 2, h // 2))),
                inspection_scope="decoded_image",
            )
    elif fmt == "xlsx":
        import pandas as pd

        with pd.ExcelFile(path) as book:
            out.update(
                sheets=book.sheet_names,
                count=len(book.sheet_names),
                count_unit="sheet",
                inspection_scope="workbook_structure",
            )
    elif fmt == "xml":
        import xml.etree.ElementTree as ET

        root = ET.parse(path).getroot()
        out.update(root_tag=root.tag, children=len(root), inspection_scope="parsed_xml")
    elif fmt == "html":
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(path.read_bytes(), "html.parser")
        out.update(
            title=soup.title.get_text(strip=True) if soup.title else None,
            links=len(soup.select("a[href]")),
            inspection_scope="parsed_html",
        )
    # PDF, DICOM, 신호, 영상 등은 오늘 등록/원천 보존만 수행합니다.
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("--id", required=True)
    p.add_argument("--source-url", required=True)
    p.add_argument("--license", required=True)
    p.add_argument("--acquired-at", required=True)
    p.add_argument("--approved", action="store_true")
    p.add_argument("--format", choices=sorted(set(FORMATS.values())))
    p.add_argument("--encoding", default="utf-8-sig")
    p.add_argument("--delimiter", default=",")
    p.add_argument("--no-header", action="store_true")
    p.add_argument("--records-key", help="JSON 배열의 점으로 구분한 Key 경로 (예: data.items)")
    a = p.parse_args()
    try:
        dest, meta = register(
            a.file,
            a.id,
            a.source_url,
            a.license,
            a.acquired_at,
            approved=a.approved,
            fmt=a.format,
            encoding=a.encoding,
            delimiter=a.delimiter,
            header=not a.no_header,
            records_key=a.records_key,
        )
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print("등록:", dest, "SHA-256:", meta["sha256"])
    print("reports/dataset_catalog.csv 및 source_review.md에 반영하세요.")

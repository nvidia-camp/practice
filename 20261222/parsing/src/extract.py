"""2단계 텍스트 추출: vector, hybrid 페이지의 텍스트층을 읽는다. 읽기 순서는 다루지 않는다."""
from pathlib import Path

import pymupdf

from . import config


def extract_text(path: Path, profile: dict) -> dict:
    targets = {p["page_number"]: p for p in profile["pages"] if p["page_type"] in ("vector", "hybrid")}
    records = []
    with pymupdf.open(path) as doc:
        for number, info in targets.items():
            text = doc[number - 1].get_text("text")
            records.append({
                "page_number": number,
                "printed_page": info["printed_page"],
                "page_type": info["page_type"],
                "method": "text_layer",
                "char_count": info["char_count"],
                "text": text,
                "figure_ids": info["figure_ids"],
                "status": config.STATUS,
            })
    return {
        "source_file": profile["source_file"],
        "source_sha256": profile["source_sha256"],
        "parser": profile["parser"],
        "pages": records,
    }

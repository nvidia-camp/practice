"""2-1단계 텍스트 정리: 머리말·쪽 번호·옆면 색인을 위치로 거르고, 깨진 기호를 바꾸고, 줄바꿈된 문장을 잇는다.

원문(vector.json)은 그대로 두고 정리본(clean.json)을 따로 만든다.
"""
import re
from collections import Counter
from pathlib import Path

import pymupdf

from . import config

PUA_RUN_RE = re.compile(r"[-]+(?:\s*[-]+)*")
SPACES_RE = re.compile(r"[ \t]+")

# 한컴 글머리표 폰트가 일반 문자로 추출된 것
BULLET_MAP = [
    (re.compile(r"^l\s+"), "• "),
    (re.compile(r"^－\s*"), "- "),
]

# 이 기호로 시작하는 줄은 새 항목이므로 앞 줄에 잇지 않는다
ITEM_START_RE = re.compile(r"^(•|-|※|○)\s")
TABLE_MARKS = {"●", "○", "√", "-"}
NEW_ITEM_RE = re.compile(r"^(•|-|※|○|●|□|√|→|\[그림|\[표|\d+(\.\d+)*[.)]?\s|[가-하][.)]\s|\(\S+\)|①|②|③|④|⑤)")


def block_zone(bbox, page_rect: pymupdf.Rect):
    """블록이 머리말·바닥글·옆면 색인 영역에 있으면 그 이름을, 본문이면 None을 돌려준다."""
    x0, y0, x1, y1 = bbox
    if y1 <= config.HEADER_MAX_Y:
        return "header"
    if y0 >= page_rect.height - config.FOOTER_MARGIN:
        return "footer"
    if x0 >= page_rect.width - config.SIDE_TAB_MARGIN or x1 <= config.SIDE_TAB_MARGIN:
        return "side_tab"
    return None


def normalize_line(line: str) -> str:
    line = SPACES_RE.sub(" ", line).strip()
    for pattern, replacement in BULLET_MAP:
        line = pattern.sub(replacement, line)
    return line


def join_lines(lines):
    """같은 블록 안에서 새 항목으로 시작하지 않는 줄은 앞 줄에 이어 붙인다.

    ●·○처럼 기호만 있는 줄은 표의 체크 표시라서 앞 줄(행 이름)에 붙인다. 예: '준비성 ● ● ● ●'
    """
    joined = []
    for line in lines:
        is_mark = line in TABLE_MARKS
        if joined and (is_mark or not NEW_ITEM_RE.match(line)):
            joined[-1] = f"{joined[-1]} {line}"
        else:
            joined.append(line)
    return joined


def continues_item(prev, bbox, first_line: str) -> bool:
    """앞 블록이 글머리표 항목이고 이 블록이 들여쓰기된 바로 다음 줄이면 같은 항목의 이어지는 줄이다."""
    if prev is None or NEW_ITEM_RE.match(first_line):
        return False
    prev_x0, prev_y1, prev_is_item = prev
    gap = bbox[1] - prev_y1
    return prev_is_item and bbox[0] > prev_x0 + 5 and 0 <= gap <= config.CONTINUATION_MAX_GAP_PT


def clean_page(page: pymupdf.Page):
    removed = Counter()
    paragraphs = []
    prev = None  # (앞 블록 x0, 앞 블록 y1, 앞 블록 마지막 문단이 글머리표 항목인가)
    for x0, y0, x1, y1, text, _, block_type in page.get_text("blocks", sort=False):
        if block_type != 0 or not text.strip():
            continue
        zone = block_zone((x0, y0, x1, y1), page.rect)
        if zone:
            removed[zone] += 1
            continue
        lines = [normalize_line(l) for l in text.split("\n")]
        lines = join_lines([l for l in lines if l])
        if paragraphs and continues_item(prev, (x0, y0, x1, y1), lines[0]):
            paragraphs[-1] = f"{paragraphs[-1]} {lines.pop(0)}"
        paragraphs.extend(lines)
        prev = (x0, y1, bool(ITEM_START_RE.match(paragraphs[-1])))

    text = "\n".join(paragraphs)
    formula_count = len(PUA_RUN_RE.findall(text))
    text = PUA_RUN_RE.sub("[수식]", text)
    return text, removed, formula_count


def clean_text(path: Path, profile: dict) -> dict:
    targets = [p for p in profile["pages"] if p["page_type"] in ("vector", "hybrid")]
    records = []
    totals = Counter()
    with pymupdf.open(path) as doc:
        for info in targets:
            text, removed, formula_count = clean_page(doc[info["page_number"] - 1])
            flags = ["formula_unreadable"] if formula_count else []
            records.append({
                "page_number": info["page_number"],
                "printed_page": info["printed_page"],
                "page_type": info["page_type"],
                "method": "text_layer_cleaned",
                "char_count": len(text),
                "text": text,
                "figure_ids": info["figure_ids"],
                "removed_blocks": dict(removed),
                "flags": flags,
                "status": config.STATUS,
            })
            totals.update(removed)
            totals["formula"] += formula_count
    return {
        "source_file": profile["source_file"],
        "source_sha256": profile["source_sha256"],
        "parser": profile["parser"],
        "rules": {
            "header_max_y": config.HEADER_MAX_Y,
            "footer_margin": config.FOOTER_MARGIN,
            "side_tab_margin": config.SIDE_TAB_MARGIN,
        },
        "summary": {
            "removed_blocks": {k: totals[k] for k in ("header", "footer", "side_tab")},
            "formula_placeholders": totals["formula"],
            "formula_pages": [r["page_number"] for r in records if r["flags"]],
        },
        "pages": records,
    }

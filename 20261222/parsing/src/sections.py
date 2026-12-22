"""2-2단계 장·절 정보: 목차 페이지에서 부·장·절 제목과 시작 쪽을 읽어 각 페이지에 붙인다.

- 목차의 쪽 번호는 인쇄 쪽 번호라서 페이지의 printed_page와 맞춘다.
- 책갈피는 번호만 있고 제목이 없어서, 결과를 검증하는 데만 쓴다.
"""
import re

import pymupdf

from . import config
from .clean import block_zone

ROMAN = {"Ⅰ": 1, "Ⅱ": 2, "Ⅲ": 3, "Ⅳ": 4, "Ⅴ": 5}
CHAPTER_RE = re.compile(r"^제\s*(\d+)\s*장\.?\s*(.+)$")
APPENDIX_RE = re.compile(r"^부록\s*(\d+)\.?\s*(.+)$")
SECTION_RE = re.compile(r"^(\d+)\.\s*(.+)$")
PAGE_NO_RE = re.compile(r"^\d{1,3}$")


def toc_lines(doc: pymupdf.Document, toc_pages):
    """목차 페이지의 줄을 (쪽, 세로 중심, x0, 텍스트)로 모은다. 머리말 영역은 뺀다."""
    lines = []
    for number in toc_pages:
        page = doc[number - 1]
        for block in page.get_text("dict")["blocks"]:
            if block["type"] != 0 or block_zone(block["bbox"], page.rect) == "header":
                continue
            for line in block["lines"]:
                text = " ".join("".join(s["text"] for s in line["spans"]).split())
                if text:
                    x0, y0, x1, y1 = line["bbox"]
                    lines.append((number, (y0 + y1) / 2, x0, text))
    return reading_order(lines)


def reading_order(lines):
    """위에서 아래로 읽되, 높이 차이가 작은 줄은 같은 행으로 보고 왼쪽부터 읽는다.

    예: 'Ⅰ'(y 145.3)과 '개요'(y 145.1)는 같은 행이므로 'Ⅰ'이 먼저다.
    """
    ordered, row = [], []
    for line in sorted(lines):
        if row and (line[0] != row[0][0] or line[1] - row[0][1] > config.TOC_SAME_ROW_PT):
            ordered.extend(sorted(row, key=lambda l: l[2]))
            row = []
        row.append(line)
    ordered.extend(sorted(row, key=lambda l: l[2]))
    return ordered


def pair_page_numbers(lines):
    """오른쪽 끝의 숫자 줄을 같은 높이의 제목 줄과 짝지어 (제목 줄 목록, {제목 줄 위치: 쪽 번호})를 돌려준다."""
    numbers = [l for l in lines if PAGE_NO_RE.match(l[3]) and l[2] >= config.TOC_PAGE_NO_MIN_X]
    titles = [l for l in lines if l not in numbers]
    paired = {}
    for page, y, _, text in numbers:
        same_row = [t for t in titles if t[0] == page and abs(t[1] - y) <= config.TOC_ROW_TOLERANCE_PT]
        if same_row:
            paired[min(same_row, key=lambda t: abs(t[1] - y))] = int(text)
    return titles, paired


def parse_toc(doc: pymupdf.Document, toc_pages):
    """목차를 부·장·절 항목 목록으로 바꾼다. 각 항목은 시작 인쇄 쪽(start)을 가진다."""
    titles, paired = pair_page_numbers(toc_lines(doc, toc_pages))
    entries = []
    part = {"no": None, "title": None}
    chapter = None
    pending_roman = None
    for line in titles:
        text = line[3]
        start = paired.get(line)
        if text in ROMAN:
            pending_roman = text
            continue
        if pending_roman:
            part = {"no": ROMAN[pending_roman], "title": f"{pending_roman} {text}"}
            chapter = None
            pending_roman = None
            continue
        if m := CHAPTER_RE.match(text) or APPENDIX_RE.match(text):
            chapter = {"no": int(m.group(1)), "title": text, "start": start}
            if start is not None:
                entries.append({"part": part, "chapter": chapter, "section": None, "start": start})
            continue
        if (m := SECTION_RE.match(text)) and start is not None:
            section = {"no": int(m.group(1)), "title": text}
            if chapter and chapter["start"] is None:
                chapter["start"] = start
            entries.append({"part": part, "chapter": chapter, "section": section, "start": start})
            continue
        if start is not None:
            # 번호 체계 밖의 항목 (예: 'AI 데이터 품질관리 가이드라인 v4.0 요약')
            entries.append({"part": {"no": None, "title": text}, "chapter": None, "section": None, "start": start})
    return entries


def label(entry):
    if entry is None:
        return {"part": None, "chapter": None, "section": None, "path": None}
    parts = [entry["part"]["title"],
             entry["chapter"]["title"] if entry["chapter"] else None,
             entry["section"]["title"] if entry["section"] else None]
    return {"part": parts[0], "chapter": parts[1], "section": parts[2],
            "path": " > ".join(p for p in parts if p)}


def assign_sections(pages, entries, toc_pages):
    """페이지마다 그 쪽까지 시작된 마지막 항목을 붙인다. 쪽 번호가 없는 페이지는 앞뒤 페이지로 정한다."""
    by_start = sorted(entries, key=lambda e: e["start"])
    numbered = [p for p in pages if p["printed_page"] is not None]
    result = {}
    for p in pages:
        if p["page_number"] in toc_pages:
            result[p["page_number"]] = {**label(None), "part": "목차", "path": "목차", "sections_started_here": []}
            continue
        printed = p["printed_page"]
        if printed is None:
            # 부 표지처럼 번호 없는 페이지: 다음 번호 페이지의 '부'에 속한다. 장·절은 없다.
            nxt = next((q for q in numbered if q["page_number"] > p["page_number"]), None)
            prv = next((q for q in reversed(numbered) if q["page_number"] < p["page_number"]), None)
            ref = nxt or prv
            active = [e for e in by_start if e["start"] <= ref["printed_page"]] if ref else []
            part = active[-1]["part"]["title"] if active else None
            result[p["page_number"]] = {**label(None), "part": part, "path": part, "sections_started_here": []}
            continue
        active = [e for e in by_start if e["start"] <= printed]
        started = [label(e)["path"] for e in by_start if e["start"] == printed]
        result[p["page_number"]] = {**label(active[-1] if active else None), "sections_started_here": started}
    return result


def check_bookmarks(doc: pymupdf.Document, entries, assigned):
    """책갈피(번호만 있음)의 시작 쪽에 붙은 장·절 번호가 책갈피 번호와 같은지 확인한다."""
    numbers_by_path = {}
    for e in entries:
        if e["chapter"] is None:
            continue
        key = (e["part"]["no"], e["chapter"]["no"], e["section"]["no"] if e["section"] else None)
        numbers_by_path[label(e)["path"]] = key

    checked, mismatches = 0, []
    for level, title, page_number in doc.get_toc():
        if level < config.BOOKMARK_SECTION_LEVEL:
            continue  # 문서 제목, '책갈피' 같은 상위 묶음은 장·절이 아니다
        raw = title.replace(",", ".").strip()  # 책갈피 오타 '1,2,1' 대응
        appendix = raw.startswith("부록")
        digits = [int(d) for d in re.findall(r"\d+", raw)]
        if not digits:
            continue
        if appendix:
            expected = (ROMAN["Ⅲ"], digits[0], digits[1] if len(digits) > 1 else None)
        elif len(digits) >= 2:
            expected = (digits[0], digits[1], digits[2] if len(digits) > 2 else None)
        else:
            continue
        info = assigned.get(page_number)
        if info is None:
            continue
        candidates = [numbers_by_path.get(path) for path in info["sections_started_here"]]
        candidates.append(numbers_by_path.get(info["path"]))
        # 장 책갈피는 장 항목 또는 그 장의 첫 절과 맞으면 된다
        ok = any(c and (c == expected or (expected[2] is None and c[:2] == expected[:2])) for c in candidates)
        checked += 1
        if not ok:
            mismatches.append({"bookmark": title, "page_number": page_number, "assigned": info["path"]})
    return {"checked": checked, "mismatches": mismatches}


def add_sections(path, cleaned: dict, profile: dict) -> dict:
    toc_pages = config.TOC_PAGES
    with pymupdf.open(path) as doc:
        entries = parse_toc(doc, toc_pages)
        assigned = assign_sections(profile["pages"], entries, toc_pages)
        check = check_bookmarks(doc, entries, assigned)
    for page in cleaned["pages"]:
        page["section"] = assigned[page["page_number"]]
    cleaned["toc"] = [{"start_printed_page": e["start"], **label(e)} for e in entries]
    cleaned["summary"]["sections"] = {
        "toc_entries": len(entries),
        "bookmark_check": check,
    }
    return cleaned

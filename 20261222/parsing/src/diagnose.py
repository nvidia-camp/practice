"""1단계 진단: 원본 해시, 이미지 분류, 페이지 판정."""
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf

from . import config

CAPTION_RE = re.compile(r"\[(그림|표)\s*[^\]]*\]")
PAGE_NUMBER_RE = re.compile(r"^\d{1,3}$")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def printed_page_number(page: pymupdf.Page):
    """바닥글 영역(아래 10%)에 숫자만 있는 블록이 있으면 인쇄 쪽 번호로 본다."""
    bottom = page.rect.height * 0.9
    for x0, y0, x1, y1, text, _, block_type in page.get_text("blocks"):
        text = text.strip()
        if block_type == 0 and y0 >= bottom and PAGE_NUMBER_RE.match(text):
            return int(text)
    return None


def find_caption(page: pymupdf.Page, bbox: pymupdf.Rect):
    """그림 바로 위나 아래에 있는 [그림 …] 또는 [표 …] 텍스트를 찾는다."""
    gap = config.CAPTION_MAX_GAP_PT
    for x0, y0, x1, y1, text, _, block_type in page.get_text("blocks"):
        if block_type != 0 or not CAPTION_RE.search(text):
            continue
        below = 0 <= y0 - bbox.y1 <= gap
        above = 0 <= bbox.y0 - y1 <= gap
        if below or above:
            return " ".join(text.split())
    return None


def count_image_pages(doc: pymupdf.Document) -> Counter:
    """이미지 내용(digest)마다 몇 쪽에 나오는지 센다."""
    pages_by_digest = defaultdict(set)
    for page in doc:
        for info in page.get_image_info(hashes=True):
            pages_by_digest[info["digest"]].add(page.number)
    return Counter({digest: len(pages) for digest, pages in pages_by_digest.items()})


def merge_strips(rects):
    """한글(HWP)은 큰 이미지를 가로 띠로 잘라 넣는다. 위아래로 맞닿고 좌우 폭이 같은 조각을 하나로 합친다."""
    tol = config.STRIP_TOLERANCE_PT
    groups = []
    for rect in sorted(rects, key=lambda r: (r.x0, r.y0)):
        last = groups[-1] if groups else None
        if (last is not None
                and abs(last["rect"].x0 - rect.x0) <= tol
                and abs(last["rect"].x1 - rect.x1) <= tol
                and abs(last["rect"].y1 - rect.y0) <= tol):
            last["rect"] |= rect
            last["parts"] += 1
        else:
            groups.append({"rect": pymupdf.Rect(rect), "parts": 1})
    return groups


def is_edge_band(rect: pymupdf.Rect, page_rect: pymupdf.Rect) -> bool:
    """페이지 맨 위나 맨 아래에 붙은 전체 폭 띠(머리말·바닥글 배경)인지 본다."""
    tol = config.STRIP_TOLERANCE_PT
    full_width = rect.width >= page_rect.width * 0.95
    thin = rect.height <= page_rect.height * config.EDGE_BAND_MAX_HEIGHT_RATIO
    at_edge = rect.y0 <= tol or rect.y1 >= page_rect.height - tol
    return full_width and thin and at_edge


def classify_images(page: pymupdf.Page, page_counts: Counter):
    """페이지의 이미지를 decoration, icon, background, figure로 나눈다."""
    page_area = page.rect.get_area()
    summary = Counter()
    candidates = []
    for info in page.get_image_info(hashes=True):
        bbox = pymupdf.Rect(info["bbox"]) & page.rect
        if bbox.is_empty:
            continue
        if page_counts[info["digest"]] >= config.DECORATION_MIN_PAGES:
            summary["decoration"] += 1
        else:
            candidates.append(bbox)

    figures = []
    for group in merge_strips(candidates):
        rect, parts = group["rect"], group["parts"]
        if is_edge_band(rect, page.rect):
            summary["decoration"] += parts
        elif rect.get_area() < page_area * config.ICON_MAX_AREA_RATIO:
            summary["icon"] += parts
        elif rect.get_area() >= page_area * config.BACKGROUND_MIN_AREA_RATIO:
            summary["background"] += parts
        else:
            summary["figure"] += 1
            figures.append({
                "figure_id": f"p{page.number + 1:03d}_f{len(figures) + 1:02d}",
                "page_number": page.number + 1,
                "bbox": [round(v, 2) for v in rect],
                "image_parts": parts,
                "caption": find_caption(page, rect),
            })
    return summary, figures


def judge_page(char_count: int, image_count: int, figure_count: int) -> str:
    if char_count >= config.MIN_TEXT_CHARS:
        return "hybrid" if figure_count else "vector"
    return "image" if image_count else "blank"


def diagnose(path: Path) -> dict:
    """PDF 한 개를 진단해 페이지 판정과 그림 후보를 돌려준다."""
    with pymupdf.open(path) as doc:
        if doc.needs_pass:
            raise ValueError(f"암호화 PDF: {path.name}")
        page_counts = count_image_pages(doc)
        pages = []
        figures = []
        totals = Counter()
        for page in doc:
            char_count = len(page.get_text("text").strip())
            image_count = len(page.get_image_info())
            summary, page_figures = classify_images(page, page_counts)
            page_type = judge_page(char_count, image_count, len(page_figures))
            if page_type != "hybrid":
                # 텍스트가 없는 페이지(표지·간지)는 페이지 전체를 OCR하므로 그림을 따로 뽑지 않는다
                summary["page_image"] = summary.pop("figure", 0)
                page_figures = []
            pages.append({
                "page_number": page.number + 1,
                "printed_page": printed_page_number(page),
                "page_type": page_type,
                "char_count": char_count,
                "images": dict(summary),
                "figure_ids": [f["figure_id"] for f in page_figures],
            })
            figures.extend(page_figures)
            totals.update(summary)
            totals[page_type] += 1
        return {
            "source_file": path.name,
            "source_sha256": file_sha256(path),
            "parser": f"PyMuPDF {pymupdf.__version__}",
            "page_count": len(doc),
            "summary": {
                "pages": {k: totals[k] for k in ("vector", "hybrid", "image", "blank")},
                "images": {k: totals[k] for k in ("decoration", "icon", "background", "figure", "page_image")},
            },
            "pages": pages,
            "figures": figures,
        }

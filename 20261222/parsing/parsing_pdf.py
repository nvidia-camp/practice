"""data/input의 PDF를 파싱해 data/output/<문서명>/ 아래에 결과를 만든다.

실행: python parsing_pdf.py
"""
import json
from pathlib import Path

from src import config
from src.diagnose import diagnose
from src.clean import clean_text
from src.extract import extract_text
from src.figures import isolate_figures
from src.sections import add_sections


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def parse_pdf(path: Path) -> dict:
    out_dir = config.OUTPUT_DIR / path.stem

    # 1단계 진단
    profile = diagnose(path)
    write_json(out_dir / "page_profile.json", profile)

    # 2단계 텍스트 추출 (vector, hybrid) · 원문 그대로
    write_json(out_dir / "vector.json", extract_text(path, profile))

    # 2-1단계 텍스트 정리 · 원문과 별도 파일
    cleaned = clean_text(path, profile)

    # 2-2단계 장·절 정보 · 목차에서 읽어 clean.json의 페이지마다 붙인다
    cleaned = add_sections(path, cleaned, profile)
    write_json(out_dir / "clean.json", cleaned)

    # 3단계 OCR: 엔진 결정 전이라 대상만 기록
    ocr_pages = [p["page_number"] for p in profile["pages"] if p["page_type"] == "image"]
    write_json(out_dir / "ocr.json", {
        "source_sha256": profile["source_sha256"],
        "pages": ocr_pages,
        "status": "not_run",
        "reason": "OCR 엔진 미정 (docs/parsing_plan.md 8절)",
    })

    # 4단계 그림 격리 (hybrid)
    write_json(out_dir / "hybrid" / "figures.json", isolate_figures(path, profile, out_dir / "hybrid"))

    return {"file": path.name, "output": str(out_dir), **profile["summary"], "clean": cleaned["summary"]}


def main() -> None:
    pdfs = sorted(config.INPUT_DIR.glob("*.pdf"))
    if not pdfs:
        raise SystemExit(f"PDF가 없습니다: {config.INPUT_DIR}")
    for path in pdfs:
        print(json.dumps(parse_pdf(path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

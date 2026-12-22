"""4단계 그림 격리: 본문 그림을 PNG로 잘라 저장한다. 그림 속 글자는 읽지 않는다."""
from pathlib import Path

import pymupdf

from . import config


def isolate_figures(path: Path, profile: dict, out_dir: Path) -> dict:
    figure_dir = out_dir / "figures"
    figure_dir.mkdir(parents=True, exist_ok=True)
    for old in figure_dir.glob("*.png"):
        old.unlink()  # 이전 실행의 그림이 섞이지 않게 비운다
    records = []
    with pymupdf.open(path) as doc:
        for fig in profile["figures"]:
            page = doc[fig["page_number"] - 1]
            # 이미지 위에 겹쳐 그린 글자·선까지 포함되도록 화면에 보이는 영역을 렌더링한다
            pix = page.get_pixmap(clip=pymupdf.Rect(fig["bbox"]), dpi=config.FIGURE_DPI)
            file_name = f"{fig['figure_id']}.png"
            pix.save(figure_dir / file_name)
            records.append({
                **fig,
                "file": f"figures/{file_name}",
                "content_status": "not_extracted",
                "status": config.STATUS,
            })
    return {
        "source_file": profile["source_file"],
        "source_sha256": profile["source_sha256"],
        "image_summary": profile["summary"]["images"],
        "figures": records,
    }

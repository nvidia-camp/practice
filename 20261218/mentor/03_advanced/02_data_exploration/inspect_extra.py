"""실습 02 확장 · 여러 형식과 파일 정보 확인."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import gzip, struct, json, xml.etree.ElementTree as ET
from common.support import (
    sample,
    sample_catalog,
    digest,
    write_json,
    write_csv,
    run_folder,
    EXPLORE_OUTPUT as OUTPUT,
)
import pandas as pd
import numpy as np


def inspect_extra():
    # Excel, XML, 신호 원본을 확인합니다. 전처리·학습은 다음 수업에서 진행합니다.
    xlsx, _ = sample("xlsx")
    xml, _ = sample("xml")
    wave, _ = sample("signal")
    # 해설 20261218-A-02-04 · Excel 시트 목록과 XML 루트 확인하기 [선택]
    # 1. ExcelFile은 통합 문서 수준에서 시트 구성을 살펴볼 수 있습니다. read_excel 기본 결과는 한 시트의 DataFrame입니다.
    # 2. ET.parse는 경로를 받아 문서 트리를 만듭니다. getroot로 루트 요소를 얻어야 아래에서 tag를 읽을 수 있습니다.
    # 3. 두 문서의 구조 정보를 신호 배열의 모양과 함께 남기면 다음 단계에서 형식별 처리 방법을 결정할 수 있습니다.
    # 확인 · extra_inspection.json에서 excel_sheets는 이름 목록, xml_root는 태그 문자열입니다. book.sheet_names와 root.tag를 확인하세요.
    # BEGIN 20261218-A-02-04
    book = pd.ExcelFile(xlsx)
    root = ET.parse(xml).getroot()
    # END 20261218-A-02-04
    # 아래에서 시트 목록을 사용한 뒤 Excel 원천의 파일 핸들을 닫습니다.
    # 직접 합성한 파형을 사용합니다. <f8은 리틀 엔디언 8바이트 실수이며 한 시점에 4개를 읽습니다.
    # reshape의 -1은 채널 수 4를 고정하고 시점 수 800을 전체 길이에서 계산합니다.
    signals = np.fromfile(wave, dtype="<f8").reshape(-1, 4)
    result = {
        "excel_sheets": book.sheet_names,
        "xml_root": root.tag,
        "signal_shape": list(signals.shape),
        "first_signal_sample": signals[0].tolist(),
        "signal_unit": "synthetic_arbitrary",
    }
    book.close()
    print(result)
    out = run_folder(OUTPUT, "catalog_")
    rows = []
    for item in sample_catalog():
        p, _ = sample(item["dataset_id"])
        # 해설 20261218-A-02-05 · 원천별 크기와 해시를 카탈로그에 기록하기 [선택]
        # 1. 카탈로그의 설명과 실제 파일을 짝짓습니다. stat().st_size는 인코딩에 영향을 받지 않는 바이트 수입니다.
        # 2. read_bytes로 읽은 값에 digest를 적용하면 줄바꿈이나 문자 변환으로 인한 해시 차이를 막을 수 있습니다.
        # 3. 아래 write_csv의 열 순서와 맞춰 한 행씩 누적합니다. 같은 파일명으로 내용만 바뀌는 경우도 해시로 비교할 수 있습니다.
        # 확인 · 제공 원천 15개를 사용하면 catalog_evidence.csv에는 머리글 외 15행이 생깁니다. 해시는 64자리 16진수입니다.
        # BEGIN 20261218-A-02-05
        rows.append(
            [
                item["dataset_id"],
                item["format"],
                item["source_url"],
                p.stat().st_size,
                digest(p.read_bytes()),
                item["status"],
            ]
        )
        # END 20261218-A-02-05
    write_csv(
        out / "catalog_evidence.csv",
        ["dataset_id", "format", "source_url", "bytes", "sha256", "status"],
        rows,
    )
    write_json(out / "extra_inspection.json", result)
    return out


if __name__ == "__main__":
    from common.progress import require

    require("20261218-A-02-04", "20261218-A-02-05")
    inspect_extra()

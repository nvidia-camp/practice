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
    # TODO 20261218-A-02-04 · Excel 시트 목록과 XML 루트 확인하기 [선택]
    # 1. 위에서 얻은 xlsx와 xml은 서로 다른 원천 파일의 경로입니다. 두 경로를 구분하세요.
    # 2. pandas로 Excel 통합 문서를 열어 시트 이름을 조회할 수 있는 객체를 book에 담으세요. 첫 시트의 표만 읽으면 안 됩니다.
    # 3. ET로 XML 파일을 파싱하고 트리에서 최상위 요소를 꺼내 root에 담으세요. 아래 신호 처리와 저장 코드는 그대로 둡니다.
    # 확인 · extra_inspection.json에서 excel_sheets는 이름 목록, xml_root는 태그 문자열입니다. book.sheet_names와 root.tag를 확인하세요.
    # BEGIN 20261218-A-02-04
    raise NotImplementedError("20261218-A-02-04 · Excel 시트 목록과 XML 루트 확인하기")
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
        # TODO 20261218-A-02-05 · 원천별 크기와 해시를 카탈로그에 기록하기 [선택]
        # 1. 반복문에서 item은 원천 설명 사전, p는 해당 파일 경로입니다. 각 회차에 한 파일만 처리하세요.
        # 2. 파일의 실제 바이트 크기와 원본 바이트를 digest로 계산한 SHA-256 문자열을 구하세요. 텍스트로 바꾸지 마세요.
        # 3. dataset_id, format, source_url, 바이트 수, 해시, status 순서의 한 행을 rows에 추가하세요. 반복문 안에서 반환하지 마세요.
        # 확인 · 제공 원천 15개를 사용하면 catalog_evidence.csv에는 머리글 외 15행이 생깁니다. 해시는 64자리 16진수입니다.
        # BEGIN 20261218-A-02-05
        raise NotImplementedError("20261218-A-02-05 · 원천별 크기와 해시를 카탈로그에 기록하기")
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

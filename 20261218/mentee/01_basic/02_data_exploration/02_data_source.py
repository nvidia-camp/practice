"""실습 02 · 실제 원천 데이터 탐색 (강의 30~37쪽)."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
from pathlib import Path
import json
import pandas as pd
from PIL import Image
from common.support import (
    ROOT,
    EXPLORE_OUTPUT as OUTPUT,
    copy_sample,
    sample,
    sample_catalog,
    run_folder,
    write_json,
    write_csv,
)

COLS = ["sepal_length_cm", "sepal_width_cm", "petal_length_cm", "petal_width_cm", "target"]


def read_iris(path):
    # 원천의 첫 행은 메타데이터입니다. 열 이름 행이 아닙니다.
    # TODO 20261218-B-02-01 · Iris 측정값을 표로 읽기 [필수]
    # 1. path가 가리키는 CSV를 pandas로 엽니다. 첫 줄은 행 수와 클래스 정보이므로 한 줄만 건너뛰세요.
    # 2. 그다음 줄부터 측정값입니다. 이를 열 이름으로 쓰지 말고 위에 정의한 COLS를 순서대로 지정하세요.
    # 3. 완성한 표를 df에 담아 DataFrame으로 반환하세요. 출력만 하면 호출부에서 행 수를 셀 수 없습니다.
    # 확인 · 제공 파일에서 크기는 150행·5열이고 첫 행의 첫 값은 5.1입니다. 149행이면 첫 측정값이 빠졌습니다.
    # BEGIN 20261218-B-02-01
    raise NotImplementedError("20261218-B-02-01 · Iris 측정값을 표로 읽기")
    # END 20261218-B-02-01


def read_geo(path):
    # TODO 20261218-B-02-02 · GeoJSON에서 지리 객체 목록 반환하기 [필수]
    # 1. path의 파일 내용을 읽어 JSON으로 해석하세요. 최상위 객체는 키로 값을 찾는 사전입니다.
    # 2. 이 사전의 features 키에 든 목록을 꺼내 반환하세요. 각 항목의 geometry와 properties를 그대로 두세요.
    # 3. 호출부는 반환값의 길이를 세고 첫 항목의 geometry.type을 읽습니다. 전체 사전이나 항목 하나를 반환하면 안 됩니다.
    # 확인 · 제공 파일에서 목록 길이는 58, 첫 지점의 유형은 Point입니다. coordinates의 두 값은 순서대로 경도와 위도입니다. 정수 인덱스 0에서 오류가 나면 반환 자료형을 확인하세요.
    # 도시 58건 중 첫 지점은 서울입니다. geometry와 properties를 유지하고 입력 파일은 수정하지 마세요.
    # BEGIN 20261218-B-02-02
    raise NotImplementedError("20261218-B-02-02 · GeoJSON에서 지리 객체 목록 반환하기")
    # END 20261218-B-02-02


def inspect_image(path):
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        # TODO 20261218-B-02-03 · 이미지 크기와 중앙 픽셀 기록하기 [필수]
        # 1. 위에서 RGB로 변환한 rgb를 사용하세요. 가로와 세로 크기를 순서대로 구하고 색상 채널 수를 확인하세요.
        # 2. 가로와 세로를 각각 2로 나눈 정수 몫으로 중앙 좌표를 정합니다. 가로 좌표를 먼저 넣어 한 픽셀을 읽으세요.
        # 3. width, height, channels는 정수, center_rgb는 빨강·초록·파랑 순서의 정수 목록으로 담은 사전을 반환하세요.
        # 확인 · 제공 PNG의 크기는 451×300, 채널은 3개입니다. 좌표 (225, 150)의 색상값은 [190, 150, 124]입니다.
        # BEGIN 20261218-B-02-03
        raise NotImplementedError("20261218-B-02-03 · 이미지 크기와 중앙 픽셀 기록하기")
        # END 20261218-B-02-03


def main():
    import argparse
    from common.own_data import load_own, inspect_registered
    from common.dry_bean import inspect_dry_bean

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--own",
        nargs="+",
        metavar="ID",
        help="등록한 실제 파일 ID (한 개 이상). 생략하면 공통 예제.",
    )
    args = p.parse_args()
    if args.own:
        folder = run_folder(OUTPUT, "inspect_own_")
        results = []
        for name in args.own:
            path, meta = load_own(name)
            result = inspect_registered(path, meta)
            result.update(
                dataset_id=name,
                source_url=meta["source_url"],
                sha256=meta["sha256"],
                local_path=path.relative_to(ROOT).as_posix(),
            )
            results.append(result)
        write_json(folder / "inspection.json", results)
        print(json.dumps(results, ensure_ascii=False, indent=2))
        print("결과:", folder)
        return
    raw = ROOT / "data/raw/files"
    iris, _ = copy_sample("iris", raw / "iris.csv")
    geo, _ = copy_sample("geo", raw / "cities.geojson")
    cat, _ = copy_sample("cat", raw / "chelsea.png")
    df = read_iris(iris)
    features = read_geo(geo)
    if not isinstance(features, list):
        raise TypeError("20261218-B-02-02 · 최상위 사전에서 features 목록만 반환하세요.")
    image = inspect_image(cat)
    result = {
        "iris": {
            "rows": len(df),
            "columns": list(df.columns),
            "dtypes": {str(k): str(v) for k, v in df.dtypes.items()},
            "missing_cells": int(df.isna().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
        },
        "geojson": {
            "features": len(features),
            "first_geometry": features[0]["geometry"]["type"] if features else None,
        },
        "image": image,
        # 제공 코드 · 원본과 복사본의 해시를 대조하고 두 시트 중 관측표만 집계합니다.
        "dry_bean": inspect_dry_bean(),
    }
    folder = run_folder(OUTPUT, "inspect_")
    write_json(folder / "inspection.json", result)
    print(df.head().to_string(index=False))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("결과:", folder)
    print(
        "reports/data_collection_plan.md 및 source_review.md의 빈칸을 채우고 catalog에 실제 파일 정보를 기록하세요."
    )


if __name__ == "__main__":
    from common.progress import require

    if "--own" not in sys.argv:
        require("20261218-B-02-01", "20261218-B-02-02", "20261218-B-02-03")
    main()

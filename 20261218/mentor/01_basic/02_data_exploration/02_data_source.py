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
    # 해설 20261218-B-02-01 · Iris 측정값을 표로 읽기 [필수]
    # 1. 첫 줄을 열어 항목의 의미를 확인합니다. skiprows=1은 맨 위의 메타데이터 한 줄만 제외합니다.
    # 2. header=None은 남은 첫 줄도 데이터로 읽게 합니다. names=COLS가 다섯 열에 의미와 순서를 부여합니다.
    # 3. df를 반환하면 아래에서 자료형과 결측·중복 수를 한 번에 확인할 수 있습니다. 중복 후보는 여기서 삭제하지 않습니다.
    # 확인 · 제공 파일에서 크기는 150행·5열이고 첫 행의 첫 값은 5.1입니다. 149행이면 첫 측정값이 빠졌습니다.
    # BEGIN 20261218-B-02-01
    df = pd.read_csv(path, skiprows=1, header=None, names=COLS)
    return df
    # END 20261218-B-02-01


def read_geo(path):
    # 해설 20261218-B-02-02 · GeoJSON에서 지리 객체 목록 반환하기 [필수]
    # 1. path.read_bytes()로 원천을 읽습니다. json.loads는 메모리에 읽어 둔 JSON을 파이썬 객체로 바꿉니다.
    # 2. 바깥 사전은 문서 한 건입니다. 그 안의 features가 지도에 그릴 개별 객체들의 목록이므로 이 목록만 넘깁니다.
    # 3. 전체 사전에 [0]을 적용하면 숫자 키를 찾다가 KeyError가 납니다. 키가 아예 없는 경우와 값이 빈 목록인 경우도 구분합니다.
    # 확인 · 제공 파일에서 목록 길이는 58, 첫 지점의 유형은 Point입니다. coordinates의 두 값은 순서대로 경도와 위도입니다. 정수 인덱스 0에서 오류가 나면 반환 자료형을 확인하세요.
    # Natural Earth 도시 58개를 읽습니다. 서울의 경도·위도는 geometry의 coordinates에 있습니다.
    # 전체 객체의 구조를 유지해야 뒤에서 Point 유형과 위치를 검사할 수 있습니다.
    # BEGIN 20261218-B-02-02
    data = json.loads(path.read_bytes())
    return data["features"]
    # END 20261218-B-02-02


def inspect_image(path):
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        # 해설 20261218-B-02-03 · 이미지 크기와 중앙 픽셀 기록하기 [필수]
        # 1. RGB 변환으로 입력 형식이 달라도 같은 세 색상 축을 사용합니다. size는 배열의 행·열과 달리 가로, 세로 순입니다.
        # 2. getbands()가 돌려주는 색상 성분의 수를 셉니다. getpixel은 정수 좌표 (x, y)를 받으므로 정수 나눗셈을 사용합니다.
        # 3. 짝수 크기에서는 두 중앙 후보 중 인덱스가 큰 쪽을 택합니다. 튜플을 목록으로 바꿔 저장 전후의 자료형을 맞춥니다.
        # 확인 · 제공 PNG의 크기는 451×300, 채널은 3개입니다. 좌표 (225, 150)의 색상값은 [190, 150, 124]입니다.
        # BEGIN 20261218-B-02-03
        width, height = rgb.size
        return {
            "width": width,
            "height": height,
            "channels": len(rgb.getbands()),
            "center_rgb": list(rgb.getpixel((width // 2, height // 2))),
        }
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
    # 세 입력을 따로 해석합니다. 원천은 data/raw/files에 두고 요약만 실행별 outputs에 저장합니다.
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

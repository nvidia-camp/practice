"""41p · 실제 제공 GeoJSON의 속성을 테이블로 펼칩니다. 좌표는 원천 보존."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.loaders import load_geo
from common.config import output, save_csv


def flatten_geo(out):
    g = load_geo()
    if g.get("type") != "FeatureCollection":
        raise ValueError("FeatureCollection 필요")

    # 해설 20261221-A-05-05 · GeoJSON의 객체별 속성 펼치기 [필수]
    # 1. 분석 단위가 지도상의 객체이므로 좌표 수에 따라 행이 늘어나지 않도록 합니다.
    # 2. json_normalize에 목록을 넘기면 각 객체가 행이 됩니다. 기본 구분자인 점이 중첩 키의 경로를 나타냅니다.
    # 3. 필요한 속성만 복사해 CSV로 내보냅니다. 원래 좌표를 다시 확인할 수 있도록 GeoJSON은 그대로 둡니다.
    # BEGIN 20261221-A-05-05
    flat = pd.json_normalize(g["features"])
    # END 20261221-A-05-05
    result = flat[["id", "properties.name", "geometry.type"]].copy()
    save_csv(result, out / "cities.csv")
    print("GeoJSON 행 수:", len(result))
    return result


if __name__ == "__main__":
    flatten_geo(output(5))

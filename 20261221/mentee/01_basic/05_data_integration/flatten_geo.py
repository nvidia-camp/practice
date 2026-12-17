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
    flat = pd.json_normalize(g["features"])
    result = flat[["id", "properties.name", "geometry.type"]].copy()
    save_csv(result, out / "cities.csv")
    print("GeoJSON 행 수:", len(result))
    return result


if __name__ == "__main__":
    flatten_geo(output(5))

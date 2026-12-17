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

    # TODO 20261221-I-05-04 · g 안의 features 목록을 꺼내 각 객체가 한 행이 되도록 중첩 필드를 펼치세요. [필수]
    # 수행 · 중첩 키를 점으로 연결한 표를 flat에 담고 좌표 목록은 여러 행으로 분해하지 마세요.
    # 확인 · id, properties.name, geometry.type을 선택할 수 있어야 합니다. 제공 자료는 58행입니다.
    # BEGIN 20261221-I-05-04
    raise NotImplementedError("20261221-I-05-04 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-I-05-04
    result = flat[["id", "properties.name", "geometry.type"]].copy()
    save_csv(result, out / "cities.csv")
    print("GeoJSON 행 수:", len(result))
    return result


if __name__ == "__main__":
    flatten_geo(output(5))

"""실습 05 · 수집 모듈과 통합 실행 사이의 연결."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import importlib
from common.support import replay
from common.api_core import collect_api as execute_api
from common.config import SPECS

weather = importlib.import_module("03_api_collection.03_weather")
earthquake = importlib.import_module("03_api_collection.03_api_collection")
collect_web = importlib.import_module("04_web_collection.04_web_scraping").collect_web
from importlib import import_module

collect_file = import_module("05_collection_pipeline.file_collector").collect_file


def collect_api(name, run_dir, mode):
    if mode == "reuse":
        return replay(name, run_dir)
    modules = {"weather": weather, "usgs": earthquake}
    module = modules[name]
    # TODO 20261218-B-05-01 · 소스별 요청과 해석 함수를 공통 수집기에 연결하기 [필수]
    # 1. 위에서 name으로 선택한 module에는 요청용 fetch와 본문 해석용 parse가 있습니다. 두 함수는 아직 실행하지 마세요.
    # 2. execute_api에 소스 이름, 실행 폴더, 실행 모드, 두 함수 자체를 순서대로 전달합니다. preview를 켜서 파생 CSV도 남기세요.
    # 3. 공통 수집기가 주는 소스 한 건의 기록 사전을 반환하세요. 위의 reuse 분기는 그대로 두세요.
    # 확인 · reuse에서는 이 코드에 도달하지 않습니다. 5교시 모의 검사에서 요청과 해석이 모두 실행되고 기록 한 건이 반환되는지 확인하세요.
    # BEGIN 20261218-B-05-01
    raise NotImplementedError("20261218-B-05-01 · 소스별 요청과 해석 함수를 공통 수집기에 연결하기")
    # END 20261218-B-05-01

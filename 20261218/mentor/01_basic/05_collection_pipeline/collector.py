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
    # reuse는 이전 응답의 해시를 확인해 복사합니다. 이 분기에서는 새 요청도 parse도 실행하지 않습니다.
    if mode == "reuse":
        return replay(name, run_dir)
    modules = {"weather": weather, "usgs": earthquake}
    module = modules[name]
    # 해설 20261218-B-05-01 · 소스별 요청과 해석 함수를 공통 수집기에 연결하기 [필수]
    # 1. 함수 이름을 넘기면 공통 수집기가 모드에 맞춰 호출 시점을 정할 수 있습니다. 괄호를 붙여 미리 호출하면 예상 인자가 빠집니다.
    # 2. name은 설정을 고르고 run_dir는 이번 실행의 원천 경로를 정합니다. live는 요청하고 snapshot은 검증된 저장 응답을 읽습니다.
    # 3. preview=True로 파생 CSV를 원천과 분리합니다. reuse는 위에서 기존 개별 실행의 해시를 확인하고 반환하므로 별도로 새 수집 경로도 검사합니다.
    # 확인 · reuse에서는 이 코드에 도달하지 않습니다. 5교시 모의 검사에서 요청과 해석이 모두 실행되고 기록 한 건이 반환되는지 확인하세요.
    # BEGIN 20261218-B-05-01
    return execute_api(name, run_dir, mode, module.fetch, module.parse, preview=True)
    # END 20261218-B-05-01

from pathlib import Path
import importlib
ROOT=Path(__file__).resolve().parents[1]
# 실습 난이도 폴더의 파일만 읽는다. 기존 셸 변수를 우선한다.
import os
from dotenv import dotenv_values
# psycopg는 PGPASSWORD를 읽습니다. 빈 값은 건너뛰므로 기존 pgpass.conf도 사용할 수 있습니다.
for name,value in dotenv_values(ROOT/'.env',encoding='utf-8-sig',interpolate=False).items():
    if name in {'DAY21_LEVEL','PGHOST','PGPORT','PGDATABASE','PGUSER','PGPASSWORD','PGPASSFILE','E5_REVISION','HF_HOME','HF_HUB_CACHE'} and value:
        os.environ.setdefault(name,value)
PERIODS=('01_etl_design','02_database_schema','03_relational_loading','04_embedding','05_vector_loading','06_incremental_loading','07_pipeline_validation','08_etl_pipeline')

def module(period,name):
    # 숫자로 시작하는 실습 폴더를 모듈 이름으로 연결한다. 파일 복제 없이 동일 함수 사용.
    return importlib.import_module(PERIODS[period-1]+'.'+name)

def output_root(period):
    return ROOT/PERIODS[period-1]/'outputs'

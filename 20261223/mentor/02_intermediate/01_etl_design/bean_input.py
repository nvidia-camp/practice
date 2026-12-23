"""Dry Bean · 1교시. 난이도 폴더에서 지정한 명령으로 실행합니다."""
from common.storage import require


def check_size(sm):
    # 해설 20261223-I-01-05 · 원본 보존과 전달 열 수 검사 [필수]
    # 1. 원천 17열에 sample_id 한 열만 붙였습니다. 정형 표에는 후보 136행이 모두 남아 있어야 합니다.
    # 2. sm의 input_rows와 processed_rows가 모두 13,611이고 processed_columns가 18인지 require로 확인하세요.
    # 3. 13,543행으로 미리 줄였다면 수신을 중단합니다.
    # BEGIN 20261223-I-01-05
    require(sm['input_rows']==sm['processed_rows']==13611 and sm['processed_columns']==18,'12/21 원천 행 수 또는 18열 불일치')
    # END 20261223-I-01-05

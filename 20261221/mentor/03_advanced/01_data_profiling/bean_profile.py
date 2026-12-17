"""Dry Bean · 1교시. 실행은 난이도 폴더의 dry_bean.py에서 합니다."""


def describe_beans(frame):
    # 해설 20261221-A-01-08 · Dry Bean의 원본 규모와 품종별 행 수 확인 [필수]
    # 1. 열 수와 행 수를 바꾸지 않도록 shape의 첫 축을 사용합니다. Citation_Request 시트는 앞에서 제외했습니다.
    # 2. isna는 결측 위치를 표시합니다. 두 번 합해 열별 건수를 전체 셀 수로 바꿉니다.
    # 3. value_counts로 품종 분포를 세고 to_dict로 이름과 수를 연결합니다. 예를 들어 BOMBAY는 522행입니다.
    # 확인 · 13,611행, 결측 0개, 7품종입니다. 사전의 모든 건수를 더하면 rows와 같아야 합니다. 숫자를 하드코딩하지 마세요.
    # BEGIN 20261221-A-01-08
    rows = frame.shape[0]
    missing = int(frame.isna().sum().sum())
    counts = frame['Class'].value_counts().to_dict()
    return rows, missing, counts
    # END 20261221-A-01-08

"""판별 기준값. docs/parsing_plan.md 4절과 같은 값을 유지한다."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "data" / "input"
OUTPUT_DIR = ROOT / "data" / "output"

# 페이지 판정: 추출 글자가 이 값 이상이면 텍스트가 있는 페이지
MIN_TEXT_CHARS = 30

# 이미지 분류
DECORATION_MIN_PAGES = 5      # 같은 이미지가 이 쪽 수 이상 반복되면 장식
ICON_MAX_AREA_RATIO = 0.05    # 페이지 면적 대비 이 비율 미만이면 아이콘
CAPTION_MAX_GAP_PT = 60       # 그림 위아래 이 거리(pt) 안의 [그림 …] 텍스트를 캡션으로 연결
STRIP_TOLERANCE_PT = 2        # 띠로 잘린 이미지 조각을 합칠 때 허용하는 좌표 오차
BACKGROUND_MIN_AREA_RATIO = 0.8  # 합친 이미지가 페이지 면적의 이 비율 이상이면 배경
EDGE_BAND_MAX_HEIGHT_RATIO = 0.15  # 페이지 위·아래 끝에 붙은 전체 폭 띠는 이 높이 비율 이하면 장식

# 텍스트 정리: 이 영역의 텍스트 블록은 본문이 아니다 (pt, 페이지 595×841 기준)
HEADER_MAX_Y = 45      # 블록 아래 끝이 이 값 이하면 머리말
FOOTER_MARGIN = 46     # 블록 위 끝이 페이지 아래에서 이 거리 안이면 바닥글(쪽 번호)
SIDE_TAB_MARGIN = 40   # 블록이 좌우 끝에서 이 거리 안에만 있으면 옆면 색인 탭
CONTINUATION_MAX_GAP_PT = 10  # 글머리표 항목 바로 아래 들여쓴 블록이 이 간격 안이면 같은 항목으로 이어 붙임

# 장·절 정보: 목차 페이지와 목차 읽기 기준 (이 PDF 전용)
TOC_PAGES = [2, 3]           # 목차가 있는 PDF 쪽
TOC_PAGE_NO_MIN_X = 500      # 이 x 이상에 있는 숫자 줄을 쪽 번호로 본다
TOC_ROW_TOLERANCE_PT = 4     # 제목 줄과 쪽 번호 줄의 높이 차이 허용값
TOC_SAME_ROW_PT = 2          # 이 높이 차이 안의 줄은 같은 행으로 보고 왼쪽부터 읽는다
BOOKMARK_SECTION_LEVEL = 3   # 이 깊이 이상의 책갈피만 장·절 검증에 쓴다

# 그림 저장 해상도
FIGURE_DPI = 200

STATUS = "review_required"

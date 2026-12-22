# PDF 파싱 기획

- 대상: `data/input/260415_[제1권] AI 데이터 품질관리 가이드 v4.0_배포용.pdf`
- 작성일: 2026-12-22

## 1. 목표

PDF를 **페이지별 텍스트 JSON**으로 바꾼다. 각 페이지에는 다음 세 가지를 함께 기록한다.

- **내용**: 페이지 텍스트
- **구분**: 페이지 유형(vector, hybrid, image, blank)과 본문 그림
- **출처**: 원본 파일, 원본 SHA-256, 쪽 번호, 읽은 방법

## 2. 폴더 구조

```
parsing/
├── README.md               환경 준비·사용법
├── requirements.txt        필수 패키지 (PyMuPDF 1.26.7)
├── requirements-ocr.txt    OCR 엔진을 정한 뒤 설치
├── .venv/                  전용 가상환경 (Git 제외)
├── parsing_pdf.py          실행 진입점 (data/input의 PDF를 모두 처리)
├── src/
│   ├── config.py           판별 기준값
│   ├── diagnose.py         1단계: 해시, 이미지 분류, 페이지 판정
│   ├── extract.py          2단계: 텍스트 추출 (원문)
│   ├── clean.py            2-1단계: 텍스트 정리
│   └── figures.py          4단계: 그림 격리
├── data/
│   ├── input/              원본 PDF (Git 제외, 수정하지 않음)
│   └── output/<문서명>/     결과 (Git 제외)
│       ├── page_profile.json
│       ├── vector.json     원문 텍스트
│       ├── clean.json      정리된 텍스트 (주 결과물)
│       ├── ocr.json
│       └── hybrid/
│           ├── figures.json
│           └── figures/    잘라낸 본문 그림 PNG
└── docs/
    └── parsing_plan.md     이 문서
```

실행: `.venv/Scripts/python.exe parsing_pdf.py` (약 40초)

## 3. 원본 진단 (PyMuPDF 1.26.7 사전 조사)

### 문서

| 항목 | 값 |
|---|---|
| 페이지 | 290쪽 |
| 생성 도구 | Hwp 2018 → Hancom PDF 1.3 (스캔본 아님) |
| 암호화 | 없음 |
| 추출 글자 | 262,230자 (한글 121,349자) |
| 글자 없는 페이지 | 표지·간지·뒤표지 1, 17, 35, 89, 267쪽 / 빈 페이지 34쪽 |
| 표 | 텍스트 + 벡터 선. `find_tables()` 기준 202쪽에서 후보 검출 |
| 책갈피 | 48개 (장·절 번호, 시작 쪽) |
| 특수 문자 | 한컴 기호 폰트 문자 410개 (U+E000~F8FF, 글머리표 등) |
| 쪽 번호 | 인쇄 쪽과 PDF 쪽의 차이가 구간마다 다름 (PDF 4쪽 = 인쇄 1쪽, PDF 19쪽 = 인쇄 14쪽). 바닥글 숫자에서 직접 읽음 (290쪽 중 277쪽 검출) |
| 머리말 | `제1권 AI 데이터 품질관리 가이드 v4.0`, 장 제목 반복 |

### 이미지 (배치 5,333개, 서로 다른 이미지 963종)

실행 결과(4-1 기준 적용) 기준이다.

| 종류 | 개수 | 내용 |
|---|---:|---|
| decoration | 4,233 | 5쪽 이상 반복되는 이미지, 페이지 위아래 끝의 전체 폭 띠. 머리말·바닥글 띠(2481×390), 구분선(4023×8), 제목 배지(303×105) |
| icon | 155 | 페이지 면적 5% 미만. 아이콘·기호 |
| background | 81 | 띠 조각을 합치면 페이지의 80% 이상을 덮는 배경 (장 표지·표지) |
| figure | 88 (74쪽) | 도식·그래프·예시 사진. 76개는 `[그림 …]` 캡션 연결 |

- **띠 조각**: 한글(HWP)은 큰 이미지를 가로 띠 여러 장으로 잘라 넣는다. 예: 18쪽 장 표지 배경 = 2482×390 띠 9장, 31쪽 도식 = 1890×378 띠 2장. 그래서 위아래로 맞닿은 조각을 먼저 합친다.
- 예: PDF 19쪽의 이미지 중 내용은 `[그림 I-1]` 도식(1280×640) 하나다. 도식 안의 연도별 데이터 종수, 가이드라인 배포 이력은 **이미지 안에만** 있다.
- 캡션 없는 figure 12개는 표 안의 예시 그림이다(예: 145쪽 DICE 설명 그림).

### 결론

- 요청 프롬프트는 스캔 PDF를 전제하지만, 이 파일은 **벡터 PDF 중심**이다. 본문은 텍스트층으로 바로 읽는다.
- OCR이 필요한 곳은 **본문 그림 88개와 표지·간지·뒤표지 5쪽**이다.
- 따라서 페이지 전체를 OCR하지 않고, 이미지를 분류해 **본문 그림만** 따로 다룬다.

## 4. 판별 기준

### 4-1. 이미지 분류

해시, 위치 좌표, 주변 텍스트만으로 판단한다. 기준값은 `src/config.py`에 있다.

| 순서 | 분류 | 기준 | 처리 |
|---|---|---|---|
| 1 | decoration | 같은 내용 해시가 5쪽 이상 | 버림 (개수만 기록) |
| 2 | (조각 합치기) | 좌우 폭이 같고(오차 2pt) 위아래로 맞닿은 조각을 하나로 | — |
| 3 | decoration | 페이지 위·아래 끝에 붙은 전체 폭 띠 (높이 15% 이하) | 버림 |
| 4 | icon | 페이지 면적 5% 미만 | 버림 |
| 5 | background | 페이지 면적 80% 이상 | 버림 |
| 6 | figure | 그 외 | 잘라서 저장, 캡션 연결 |

- 캡션: 그림 위아래 60pt 안의 `[그림 …]`·`[표 …]` 텍스트. 없으면 `null`로 두고 검토한다.
- image·blank 페이지(글자 없음)는 페이지 전체를 OCR하므로 그림을 따로 뽑지 않는다.

### 4-2. 페이지 판정

| 판정 | 기준 | 처리 |
|---|---|---|
| vector | 글자 ≥ 30, figure 없음 | 텍스트 추출 |
| hybrid | 글자 ≥ 30, figure 있음 | 텍스트 추출 + 그림 격리 |
| image | 글자 < 30, 이미지 있음 | 페이지 OCR |
| blank | 글자 < 30, 이미지 없음 | 기록만 |

- 이미지 면적 합계는 쓰지 않는다. 장식이 많아 합계가 100%를 넘어도 스캔본이 아니다.
- 30자는 머리말·쪽 번호만 있는 페이지를 거르는 값이다 (간지 89쪽 = 18자).
- 실행 결과: vector 210쪽, hybrid 74쪽, image 5쪽(1, 17, 35, 89, 267), blank 1쪽(34)

### 4-3. 프롬프트와 다른 점

프롬프트는 복합 PDF를 "처리하지 말고 격리"하라고 한다. 이 문서는 문서 단위로 보면 전체가 복합이라 결과가 나오지 않는다. 그래서 **페이지 단위로 판정**하고, 하이브리드 페이지에서도 **텍스트는 추출하고 그림만 격리**한다.

## 5. 파이프라인

```mermaid
flowchart TD
    IN["원본 PDF"] --> HASH["SHA-256 기록<br/>암호화 확인"]
    HASH --> DIAG["1단계 · 진단"]

    DIAG --> CLS{"이미지 분류<br/>(띠 조각 합친 뒤)"}
    CLS -->|"5쪽 이상 반복"| DECO["decoration · 버림"]
    CLS -->|"면적 5% 미만 · 80% 이상"| ICON["icon·background · 버림"]
    CLS -->|"그 외"| FIG["figure"]

    FIG --> JUDGE{"페이지 판정"}
    DIAG --> JUDGE
    DECO --> PROFILE[("page_profile.json")]
    ICON --> PROFILE

    JUDGE -->|vector| TXT["2단계 · 텍스트 추출"]
    JUDGE -->|hybrid| TXT
    JUDGE -->|hybrid| ISO["4단계 · 그림 격리"]
    JUDGE -->|image| OCR["3단계 · OCR"]
    JUDGE -->|blank| PROFILE

    TXT --> VJSON[("vector.json")]
    VJSON --> CLEAN["2-1단계 · 텍스트 정리"]
    CLEAN --> CJSON[("clean.json")]
    ISO --> HJSON[("hybrid/figures.json<br/>figures/*.png")]
    OCR --> OJSON[("ocr.json")]

    CJSON --> REVIEW["사람 검토"]
    HJSON --> REVIEW
    OJSON --> REVIEW
    REVIEW -.-> NEXT["후속 개발"]

    classDef later stroke-dasharray: 5 5
    class OCR,NEXT later
```

점선 테두리는 1차 범위 밖이다.

## 6. 단계

| 단계 | 상태 |
|---|---|
| 1. 진단 | **완료** |
| 2. 텍스트 추출 | **완료** (284쪽, 원문 그대로) |
| 2-1. 텍스트 정리 | **완료** (284쪽) |
| 3. OCR | 미실행. `ocr.json`에 대상 5쪽과 `status: not_run`만 기록 |
| 4. 그림 격리 | **완료** (88개) |

| 단계 | 대상 | 할 일 | 결과 |
|---|---|---|---|
| 1. 진단 | 전체 | SHA-256, 페이지별 글자 수, 인쇄 쪽 번호, 이미지 분류, 페이지 판정 | `page_profile.json` |
| 2. 텍스트 추출 | vector, hybrid | `get_text('text')`로 페이지별 추출. 원문 보존용 | `vector.json` |
| 2-1. 텍스트 정리 | vector, hybrid | 6-1 규칙으로 잡음 제거, 기호 변환, 줄 잇기 | `clean.json` |
| 3. OCR | image (5쪽) | 300 dpi 렌더링 → OCR. 책갈피 제목으로 대체할지 먼저 판단 | `ocr.json` |
| 4. 그림 격리 | hybrid의 figure | 화면에 보이는 영역을 200 dpi PNG로 잘라 저장, 캡션·위치 기록. 그림 속 글자는 읽지 않음 | `hybrid/figures.json` |

### 6-1. 텍스트 정리 규칙 (`src/clean.py`)

내용이 아니라 **위치**로 잡음을 거른다. 본문에 같은 문장이 있어도 지워지지 않는다.

| 대상 | 규칙 | 결과 |
|---|---|---|
| 머리말 | 블록 아래 끝 y ≤ 45pt | 279개 제거 (`제1권 …`, 장 제목 반복) |
| 바닥글 | 블록 위 끝이 페이지 아래 46pt 안 | 277개 제거 (쪽 번호) |
| 옆면 색인 탭 | 블록이 좌우 끝 40pt 안 | 262개 제거 (`부 록`, `Ⅲ` 등) |
| 글머리표 | 줄 맨 앞 `l` → `•`, `－` → `-` | 한컴 기호 폰트가 일반 문자로 추출된 것 |
| 표 체크 표시 | `●`, `○`, `√`, `-`만 있는 줄은 앞 줄에 붙임 | `준비성 ● ● ● ●` |
| 줄바꿈된 문장 | 같은 블록에서 새 항목으로 시작하지 않는 줄을 앞 줄에 이음. 글머리표 항목 바로 아래(간격 10pt 이하) 들여쓴 블록도 이음 | 문장 단위로 복원 |
| 수식 | 수식 폰트 문자(U+E000~F8FF)를 `[수식]`으로 바꾸고 페이지에 `formula_unreadable` 표시 | 15쪽, 68곳 |

- 지운 블록은 모두 확인했다. 머리말 15종, 바닥글 1종(쪽 번호), 색인 탭 8종이고 본문은 없다.
- 글자 수: 원문 262,195자 → 정리본 251,528자
- 장 제목 반복은 지웠으므로, 장·절 정보는 책갈피로 따로 붙인다(후속 개발).

### 후속 개발

- **장·절 메타데이터**: 책갈피(48개)로 페이지마다 장·절 부여
- **표 복원**: 선 좌표로 행·열 구조 복원 (지금은 표가 줄 단위 텍스트)
- **수식·그림 읽기**: `formula_unreadable` 15쪽과 그림 88개. OCR은 "2020년 / 170종"처럼 조각으로 나와서 VLM 설명 생성이 더 맞다.
- 읽기 순서 정렬 (2단 배치 페이지)
- 검색용 청크 분할

## 7. 출력 형식

### `vector.json`

```json
{
  "source_file": "260415_[제1권] AI 데이터 품질관리 가이드 v4.0_배포용.pdf",
  "source_sha256": "...",
  "parser": "PyMuPDF 1.26.7",
  "pages": [
    {
      "page_number": 19,
      "printed_page": 14,
      "page_type": "hybrid",
      "method": "text_layer",
      "char_count": 591,
      "text": "...",
      "figure_ids": ["p019_f01"],
      "status": "review_required"
    }
  ]
}
```

### `clean.json` (주 결과물)

`vector.json`과 같은 페이지 구조에 정리 결과를 더한다.

```json
{
  "page_number": 20,
  "printed_page": 15,
  "page_type": "hybrid",
  "method": "text_layer_cleaned",
  "char_count": 498,
  "text": "2 목적\n• 인공지능 학습용 데이터 품질의 중요성이 점차 강조되고 있으나, 구체적인 품질관리 방법이나 절차 등에 대해서는 …",
  "figure_ids": ["p020_f01"],
  "removed_blocks": {"header": 1, "footer": 1, "side_tab": 2},
  "flags": [],
  "status": "review_required"
}
```

- `removed_blocks`: 이 페이지에서 위치 규칙으로 지운 블록 수
- `flags`: `formula_unreadable`이면 `[수식]` 자리에 읽지 못한 수식이 있다
- 문서 상단 `summary`에 전체 제거 수, 수식 페이지 목록을 기록한다

### `hybrid/figures.json`

```json
{
  "source_sha256": "...",
  "image_summary": {"decoration": 4233, "icon": 155, "background": 81, "figure": 88},
  "figures": [
    {
      "figure_id": "p019_f01",
      "page_number": 19,
      "bbox": [67.0, 291.0, 539.0, 533.0],
      "image_parts": 1,
      "caption": "[그림 I-1] 인공지능 학습용 데이터 품질관리 체계 수립 추진 배경",
      "file": "figures/p019_f01.png",
      "content_status": "not_extracted",
      "status": "review_required"
    }
  ]
}
```

- `page_number`는 1부터 센다.
- `bbox`는 왼쪽·위·오른쪽·아래 pt 좌표다.
- `image_parts`는 합친 띠 조각 수다.
- `content_status`는 그림 속 글자를 읽으면 `ocr` 또는 `vlm`으로 바뀐다.

## 8. 정해야 할 것

| 항목 | 제안 |
|---|---|
| 하이브리드 격리 단위 | 그림 (텍스트는 추출) |
| 이미지 분류 기준값 | 현재 값(`src/config.py`)으로 88개 검출. 캡션 75개와 거의 일치해 유지 |
| 표지·간지·뒤표지 5쪽 | OCR 또는 책갈피 제목 |
| 그림 읽기 (후속) | VLM |
| OCR 엔진 (필요 시) | Tesseract + kor부터 |
| 원본 PDF 커밋 | **결정**: `.gitignore` (public 저장소) |

## 9. 실습과의 연결

- 2교시 `pdf_pages()`: 페이지별 기록, 글자 없는 페이지를 `ocr_review_required`로 표시
- 2교시 Biber 표, 머리말 후보: 표 복원과 장식 판정의 기초
- 4교시 Gray → Otsu: OCR 전처리

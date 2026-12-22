# PDF 파싱 · AI 데이터 품질관리 가이드 v4.0

방향과 판정 기준은 [docs/parsing_plan.md](docs/parsing_plan.md)에 있어요.

## 환경

이 폴더 전용 가상환경 `.venv`를 써요. 실습 공용 환경(`envs/.venv`)과 분리해서 패키지 버전을 이 폴더에서만 관리해요.

| 항목 | 값 |
|---|---|
| Python | 3.13 (64-bit, Windows) |
| 필수 패키지 | `requirements.txt` · PyMuPDF 1.26.7 |
| OCR 패키지 | `requirements-ocr.txt` · OCR 엔진을 정한 뒤 설치 |

### 처음 만들 때

```bash
cd 20261222/parsing
py -3.13 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

### 사용할 때

```bash
source .venv/Scripts/activate        # Git Bash
# .venv\Scripts\Activate.ps1         # PowerShell
python -c "import sys; print(sys.executable)"   # parsing\.venv 경로인지 확인
```

VS Code에서는 **Python: Select Interpreter**로 `parsing/.venv/Scripts/python.exe`를 고르세요.

패키지를 추가하면 `requirements.txt`에 버전을 고정해서 적어요.

## 실행

```bash
.venv/Scripts/python.exe parsing_pdf.py
```

`data/input/`의 PDF를 모두 처리해 `data/output/<문서명>/`에 결과를 만들어요. 기준값은 `src/config.py`에서 바꿔요.

| 결과 | 내용 |
|---|---|
| `clean.json` | **주 결과물.** 정리된 페이지별 텍스트 |
| `vector.json` | 원문 텍스트 (정리 전, 비교용) |
| `page_profile.json` | 페이지 판정, 이미지 분류 |
| `hybrid/figures.json`, `hybrid/figures/` | 본문 그림과 캡션 |
| `ocr.json` | OCR 대상 페이지 (아직 미실행) |

## 데이터

- 원본 PDF는 `data/input/`에 둬요. Git에는 올리지 않아요(`.gitignore`).
- 결과 JSON은 `data/output/`에 생겨요. 스크립트로 다시 만들 수 있어서 Git에 올리지 않아요.

# Advanced · 강사용

교시 폴더에서 Git Bash를 열었다면 `cd ..`로 `03_advanced`에 먼저 이동하세요. 아래 명령은 모두 난이도 폴더 기준입니다.

번호를 검색하면 정답과 구현 이유, 주요 인자, 확인할 결과가 나옵니다. BEGIN과 END 안이 수강생이 작성할 부분입니다.

## 4교시 · HTML 원천과 링크 추출

강의 48~57쪽 · 실습 30분

| 구분 | 번호 | 난이도 폴더 기준 위치 | 작성 목표 |
|---|---|---|---|
| 필수 | 20261218-A-04-01 | `04_web_collection/04_web_scraping.py` | 본문에서 첫 번째 제목 요소 찾기 |
| 필수 | 20261218-A-04-02 | `04_web_collection/04_web_scraping.py` | 주소가 있는 링크를 문서 순서대로 추출하기 |
| 필수 | 20261218-A-04-03 | `04_web_collection/04_web_scraping.py` | 상대 링크와 문서 요약 필드 추가하기 |
| 선택 | 20261218-A-04-04 | `04_web_collection/download_file.py` | 파일 응답을 받아 ZIP 검사에 넘기기 |
| 선택 | 20261218-A-04-05 | `04_web_collection/fetch_allowed_html.py` | 웹 수집 후보의 주소를 정규화하기 |

### 필수 실행

위 필수 구간을 저장한 뒤 동작을 먼저 검사하세요.

```bash
python check.py 4
```

```bash
python 04_web_collection/04_web_scraping.py
```

제공된 nginx 기본 HTML은 실제 배포 파일입니다. USGS 웹 응답은 아니며 로컬 HTML Parsing 실습에 사용합니다. `04_web_collection/outputs/web_*/raw/web_raw.html`과 `extracted.json`을 비교합니다. 브라우저로 접근이 허용된 경우 강사가 검토한 실제 USGS 페이지를 브라우저에서 HTML 파일로 저장한 후, 실제 저장 시각을 입력하여 등록합니다.
```bash
python 04_web_collection/register_html.py "C:/workspace/usgs_api_docs.html" --acquired-at "실제 ISO8601 시각(+09:00)" --approved
python 04_web_collection/04_web_scraping.py --html usgs
```

등록 전에 reports/source_review.md의 승인/권리 조건을 작성합니다. 자동 방문은 허용 여부가 확인된 경우에만 합니다.

제공 파일의 첫 제목은 Welcome to nginx!이고 링크는 2개입니다. 등록한 개인 파일은 `python 04_web_collection/04_web_scraping.py --html own --html-id 실제ID`로 처리합니다.

### 선택 실습과 제공 예제

```bash
python check.py 4 --extra
```

파일 요청과 후보 주소 처리는 선택 과제입니다. 먼저 모의 검사로 확인하세요.

이용 조건·접근 허용 범위와 조직 정책을 강사와 확인한 경우에만 다음 명령을 실행하세요. 파일 수집과 웹 방문 없이도 기본 실습을 끝낼 수 있습니다.

- `python 04_web_collection/download_file.py --approved` : 출처 검토 후 UCI ZIP 원본 수집. 기존 제공 Iris CSV와 구분.
- `python 04_web_collection/fetch_allowed_html.py --approved --pages 1` : 강사가 USGS 약관/robots/허용 URL을 직접 검토한 경우에만. 심화는 `--pages 2`까지. 서버 정책이 불명확하거나 제한되면 중단.

### 강사 확인 포인트

h1과 브라우저 탭의 title을 구별합니다. 주소가 없는 링크, 제목이 없는 HTML도 모의 검사로 보여 줍니다.

[전체 순서와 제출 문서](../README.md)

# 데이터 수집 계획서 (Data Collection Plan)
- 작성자: [직접 작성]
- 작성일 / 버전: [직접 작성] / v0.1
- 작성 시점: 실습 02, API 호출 전

## 1. 수집 요구사항 및 범위
| 구분 | 계획 |
|---|---|
| 수집 목적 | [왜 수집하는지 1문장] |
| 날씨 | Open-Meteo, 서울 위경도(37.5665, 126.9780), forecast_days=1, Asia/Seoul |
| 필수 항목 / 목표 | time, temperature_2m, precipitation / 24 시간행 목표 |
| 지진 | USGS, 2014-01-01~02 UTC, minmagnitude=4, limit=10, time-asc |
| 필수 항목 / 목표 | features의 id, properties, geometry / 최대 10개; 실제 건수는 응답에 따름 |
| Web/File | 제공 nginx HTML 및 Iris CSV; 승인 시 USGS 실제 HTML |
| 저장 | data/raw/api/ 실행별 원천, 교시별 outputs/ 파생/manifest, reports/ 문서 |
| 수집 방식 | [Live / 승인 Snapshot / 제공 파일; 실제 선택] |
| 완료 기준 | [실제 응답/형식/수량/필수 항목/원천 보존/해시 기준] |
| 직접 찾은 후보 데이터 | [공식 URL, 활용 목적, 필요 필드; 미확보면 명시] |

## 2. 최소 품질관리 계획
| 지표 | 검사 규칙 / 판정 기준 |
|---|---|
| 원본 무결성 | SHA-256 일치, 원천 덮어쓰기 금지 |
| 완전성 | [필수 항목과 결측 검사 기준] |
| 유효성 | [자료형, 배열 길이, 단위, 날짜 범위 등] |
| 적시성 | [예보 기준 시각/시간대, 수집 일시] |
| 오류 대응 | [HTTP 오류, 204, Timeout, Snapshot 여부] |

## 3. 수집 설계 (간략)
API GET → HTTP/JSON 검사 → 원천 저장 → 파생 CSV → Manifest. HTML 원천 → BeautifulSoup → extracted.json. 실제 수집 결과는 보고서에 기록합니다.

## Dry Bean · 2교시 확인 기록

콩 한 알에서 예측할 항목과 필요한 측정값, 목표 행 수, 인용 시트 제외 기준을 작성하세요.

| 확인 항목 | 직접 확인한 내용 | 근거 파일·판단 |
|---|---|---|
| 원천·목적 |  |  |
| 기준·결과 |  |  |
| 후속 조치 |  |  |

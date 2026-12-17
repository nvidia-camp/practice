# 데이터 출처 및 이용조건 검토서 (Source & Usage Review)
- 작성 시점: 수집 전 · 강사용 사전 검토 예시
- 확인 범위: 기존 공식 문서와 제공 파일의 출처·해시 확인. 실제 조직/기관 승인과 네트워크 검증은 별도.

| 출처 | 방식 | 근거 | 제한 및 판정 |
|---|---|---|---|
| Open-Meteo | GET API | https://open-meteo.com/en/terms | CC BY 4.0 출처 표시; 교육 등 비상업적 무료 API 조건 및 제한 준수. 강사 확인 후 조건부 사용 |
| USGS | GET API | https://earthquake.usgs.gov/fdsnws/event/1/ ; https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted | USGS 출처 표시; API 한도 및 권리 검토 후 사용. 실시간 요청 미검증 |
| nginx 기본 HTML | 제공 파일 | https://nginx.org/en/download.html | 제공 강의 내장 배포 샘플로 구조 탐색; 웹사이트를 직접 방문한 응답이 아님. 재배포 시 원 패키지 고지 검토 |
| Iris | 제공 CSV | https://archive.ics.uci.edu/dataset/53/iris | Fisher/UCI 출처, CC BY 4.0. scikit-learn 교정본 명시 |
| USGS HTML | 브라우저 저장/자동 방문(선택) | https://earthquake.usgs.gov/robots.txt | 실제 허용 정책 미확인. 검토 완료 전 자동 방문 금지 |
| NYC 311 | API 선택 | https://data.cityofnewyork.us/d/erm2-nwe9 | 주소·좌표 미수집, 사용 조건 확인 후 제한된 페이지 호출 |
| NAVER | 선택 조회 | https://developers.naver.com/products/terms/ | 조회만 수행, 저장·변환 금지, 키는 환경변수 |

제공 파일의 원래 최초 취득 시각은 확인되지 않아 비워 둡니다. Snapshot 최초 취득 일시와 이번 처리 시각은 분리합니다. 실제 강사 PC에서 확인한 날과 승인 여부를 수업 전에 갱신합니다.

## Dry Bean · 2교시 추가 검토

| 구분 | 작성 내용 |
|---|---|
| 검토일·범위 | 2026-12-16 · UCI 데이터셋 602의 XLSX와 이를 분석한 수업 자료 |
| 출처 | [UCI Dry Bean 공식 페이지](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset) · [DOI 10.24432/C50S4B](https://doi.org/10.24432/C50S4B) |
| 저작자 | Murat KOKLU, Ilker Ali OZKAN (2020). Dry Bean [Dataset]. UCI Machine Learning Repository. |
| 허용 조건 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 저자, 출처와 라이선스 링크를 제공하고 변경한 경우 내용을 표시한다. |
| 자료 점검 | 데이터 시트에서 콩의 측정값과 품종을 확인했다. 원본 Excel과 ARFF는 같은 표본이므로 합산하지 않는다. |
| 배포 결정 | 원문 통합 문서, 저자 표기, 이용 조건을 함께 전달한다. 강의용 CSV를 배포할 때에는 제외 행과 열 이름 변경 내역도 동봉한다. |

[전체 예시](../../문서작성예시/source_review_example.md)

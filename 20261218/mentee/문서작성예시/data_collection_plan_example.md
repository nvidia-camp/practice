# 데이터 수집 계획서 (Data Collection Plan)

- 문서 버전: v0.1 (수업 예시)
- 작성 시점: 수집 전 · 출처·범위 확정 시
- 작성 목적: 요구사항을 실제 URL, 파라미터, 저장 위치와 완료 기준으로 구체화합니다.
- 예시 상태: 계획 예시
- 대상: Open-Meteo · 서울 날씨
- 권장 저장 위치: reports/data_collection_plan.md

| 항목 | 작성 예시 |
| --- | --- |
| 수집 목적 / 대상 | 시간별 기온·강수량 예보 확보 |
| 원천 / 요청 | https://api.open-meteo.com/v1/forecast · GET |
| 조건 | latitude=37.5665, longitude=126.9780, forecast_days=1, timezone=Asia/Seoul |
| 필수 항목 | hourly.time, hourly.temperature_2m, hourly.precipitation, hourly_units, timezone |
| 목표 / 저장 | 24시간 예보 기준 예상 24개 시각; 실제 응답 확인 / data/raw/api/weather_raw.json |
| 완료 기준 | HTTP·응답 형식 검사, 배열 길이 일치, 원천 보존 및 출처 기록 |

## 비고
22페이지의 03_weather.py 예제와 같은 조회 조건입니다. 24건은 예상값이며 실측 수집 건수가 아닙니다. 이용조건 검토를 통과한 후 실행합니다.

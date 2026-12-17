from pathlib import Path
from common.api_settings import email_ok, setting

SPECS = {
    "weather": {
        "url": "https://api.open-meteo.com/v1/forecast",
        "params": {
            "latitude": 37.5665,
            "longitude": 126.9780,
            "hourly": "temperature_2m,precipitation",
            "forecast_days": 1,
            "timezone": "Asia/Seoul",
        },
        "file": "weather_raw.json",
        "target": 24,
        "license": "Open-Meteo CC BY 4.0; educational non-commercial API terms",
    },
    "usgs": {
        "url": "https://earthquake.usgs.gov/fdsnws/event/1/query",
        "params": {
            "format": "geojson",
            "starttime": "2014-01-01",
            "endtime": "2014-01-02",
            "minmagnitude": 4,
            "limit": 10,
            "orderby": "time-asc",
        },
        "file": "api_raw.json",
        "target": 10,
        "license": "USGS attribution; check source policy",
    },
    "geo": {
        "url": "https://geocoding-api.open-meteo.com/v1/search",
        "params": {"name": "Seoul", "count": 5, "language": "ko", "countryCode": "KR"},
        "file": "geocoding_raw.json",
        "target": 5,
        "license": "Open-Meteo / GeoNames attribution",
    },
    "soda": {
        "url": "https://data.cityofnewyork.us/resource/erm2-nwe9.json",
        "params": {
            "$select": "unique_key,created_date,complaint_type,agency,borough",
            "$where": "created_date >= '2025-01-01T00:00:00' AND created_date < '2025-01-02T00:00:00'",
            "$order": "created_date ASC, unique_key ASC",
            "$limit": 10,
            "$offset": 0,
        },
        "file": "nyc311_raw.json",
        "target": 10,
        "license": "NYC Open Data terms; check use and attribution",
    },
    "sec": {
        "url": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json",
        "params": {},
        "file": "companyfacts_raw.json",
        "target": None,
        "license": "SEC EDGAR Fair Access; review filing reuse",
    },
}
TIMEOUT = (5, 20)


def headers_for(name):
    headers = {"User-Agent": "ClassDataCollection/1.0"}
    # 1. 날씨와 지진 요청은 개인 설정을 조회하지 않습니다.
    # 2. NYC 311의 X-App-Token은 토큰이 준비된 요청에만 보냅니다.
    # 3. SEC는 요청자를 식별하도록 User-Agent에 연락처를 함께 보냅니다.
    if name == "soda":
        token = setting("SOCRATA_APP_TOKEN")
        if token:
            headers["X-App-Token"] = token
    if name == "sec":
        contact = setting("SEC_CONTACT_EMAIL")
        if not email_ok(contact):
            raise ValueError("SEC 실시간 조회는 .env의 SEC_CONTACT_EMAIL을 확인하세요.")
        headers["User-Agent"] = "DataCollectionLab " + contact
    return headers

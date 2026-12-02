# Fixture와 Live 구분
`python -m tools.demo_server` → 8011 통합 메모리 Fixture. `python -m tools.fixture_server` → 8010 기존 Agent 오류 Fixture 전용 (/__cases). 실제 8000 Live와 구분. 새 브라우저 데이터는 서버 종료 시 사라진다.

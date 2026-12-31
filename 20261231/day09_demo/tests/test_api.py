"""API 입력 검증, 요청별 기록 분리, 실행 모드와 응답 형식 테스트."""
from fastapi.testclient import TestClient
import pytest

from app.agent import build_graph
from app.core.runtime import Runtime
from app.core.settings import Settings
from app.main import create_app
from app.tools.power_tool import fake_power, sample_days
from app.tools.report_tool import fake_report


@pytest.fixture
def client():
    with TestClient(create_app(lambda: Runtime(Settings()))) as c:
        yield c


def test_runtime_assembled_once():
    calls = []

    def factory():
        calls.append(1)
        return Runtime(Settings())

    with TestClient(create_app(factory)) as c:
        assert not calls
        assert c.get("/health").json() == {"status": "ok", "mode": "mock"}
        assert c.post("/graph/ask", json={"task": "help"}).status_code == 200
        assert len(calls) == 1


def test_fresh_trace(client):
    x = client.post("/graph/ask", json={"task": "power", "days": sample_days()}).json()
    assert x["status"] == "ok" and x["attempts"] == 1
    assert x["trace"] == ["prepare", "power", "verify", "finalize"]
    assert "1234.0 GWh" in x["answer"]
    y = client.post("/graph/ask", json={"task": "help"}).json()
    assert y["trace"] == ["prepare", "help", "verify", "finalize"] and y["attempts"] == 0


def test_reject_internal_fields(client):
    assert client.post("/graph/ask", json={"task": "help", "trace": ["fake"]}).status_code == 422


def test_reject_missing_day_in_graph(client):
    r = client.post("/graph/ask", json={"task": "power", "days": sample_days()[:-1]})
    assert r.status_code == 200
    assert r.json()["status"] == "failed" and r.json()["attempts"] == 0
    assert r.json()["trace"] == ["prepare", "unsupported", "verify", "finalize"]


def test_report_disabled_even_in_live_mode():
    with TestClient(create_app(lambda: Runtime(Settings(mode="live")))) as c:
        x = c.post("/graph/ask", json={"task": "report", "query": "보고서 조회 요청"}).json()
    assert x["status"] == "failed" and x["attempts"] == 1
    assert "report_live_disabled" in x["answer"]


def test_mock_report(client):
    r = client.post("/graph/ask", json={"task": "report", "query": "보고서 조회 요청"}).json()
    assert r["status"] == "ok" and r["attempts"] == 1 and "[모의]" in r["answer"]


def test_bad_power_result_is_not_retried():
    def wrong_unit(days):
        return {**fake_power(days), "unit": "W"}

    out = build_graph(fake_report, wrong_unit).invoke({"task": "power", "days": sample_days()})
    assert (out["error"], out["attempts"], out["status"]) == ("power_contract", 1, "failed")


def test_env_file(tmp_path, monkeypatch):
    f = tmp_path / ".env"
    f.write_text("DEMO_MODE=live\nDEMO_PORT=8031\n", encoding="utf-8-sig")
    monkeypatch.delenv("DEMO_MODE", raising=False)
    monkeypatch.delenv("DEMO_PORT", raising=False)
    assert Settings.load(f).mode == "live" and Settings.load(f).port == 8031
    monkeypatch.setenv("DEMO_MODE", "mock")
    assert Settings.load(f).mode == "mock"

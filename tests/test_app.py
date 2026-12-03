from fastapi.testclient import TestClient

from app.main import app
from app.analytics import overview, top_batters, top_bowlers


client = TestClient(app)


def test_overview_uses_real_dataset():
    summary = overview()
    assert summary["matches"] > 1000
    assert summary["deliveries"] > 200000
    assert summary["seasons"] >= 15


def test_top_tables_are_populated():
    assert len(top_batters(10)) == 10
    assert len(top_bowlers(10)) == 10


def test_dashboard_route():
    response = client.get("/")
    assert response.status_code == 200
    assert "IPL InsightX" in response.text


def test_overview_api():
    response = client.get("/api/overview")
    assert response.status_code == 200
    assert "matches" in response.json()

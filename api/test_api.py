from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_index_returns_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "美元兌台幣趨勢" in response.text


def test_rates_rejects_invalid_days():
    response = client.get("/api/rates?days=0")
    assert response.status_code == 422

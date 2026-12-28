from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


def test_index_returns_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "美元兌台幣趨勢" in response.text


def test_rates_rejects_invalid_days():
    response = client.get("/api/rates?days=0")
    assert response.status_code == 422


def test_ask_returns_answer(monkeypatch):
    monkeypatch.setattr(main, "ask", lambda question: {"answer": "測試回答", "queries": []})
    response = client.post("/api/ask", json={"question": "最新匯率？"})
    assert response.status_code == 200
    assert response.json()["answer"] == "測試回答"


def test_ask_rejects_empty_question():
    response = client.post("/api/ask", json={"question": ""})
    assert response.status_code == 422

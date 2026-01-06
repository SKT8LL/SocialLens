import os
from fastapi.testclient import TestClient

from api.main import app

API_KEY = os.getenv("API_KEY", "test-key")
client = TestClient(app, headers={"X-API-Key": API_KEY})


def test_health_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_analyze_returns_explain_and_ask_back():
    payload = {"emotion": "happy", "user_text": "안녕하세요", "history": []}
    resp = client.post("/analyze", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "explain" in data
    explain = data["explain"]
    assert explain["face_detected"] is True
    assert explain["primary_emotion"]["label"] == "happy"
    assert "notes" in explain
    assert "ask_back" in data


def test_analyze_blocks_harmful_content():
    payload = {"emotion": "sad", "user_text": "자해", "history": []}
    resp = client.post("/analyze", json=payload)
    assert resp.status_code == 400


def test_analyze_requires_text():
    payload = {"emotion": None, "user_text": "   ", "history": []}
    resp = client.post("/analyze", json=payload)
    assert resp.status_code == 400

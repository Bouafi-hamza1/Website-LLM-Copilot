import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.main import app  # noqa: E402

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["chunks"] >= 2


def test_chat_grounded(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = client.post("/api/chat", json={"message": "How much is the Business plan?"})
    assert r.status_code == 200
    assert r.json()["sources"][0]["source"] == "pricing.md"


def test_validation():
    assert client.post("/api/chat", json={"message": ""}).status_code == 422
    assert client.post("/api/chat", json={"message": "x" * 501}).status_code == 422
    assert client.post("/api/chat", json={}).status_code == 422


def test_widget_served():
    assert "api/chat" in client.get("/widget.js").text

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_create_conversation():
    r = client.post("/api/conversations")
    assert r.status_code == 200
    assert "id" in r.json()


def test_get_messages_unknown_conversation():
    r = client.get("/api/conversations/999999/messages")
    assert r.status_code == 404

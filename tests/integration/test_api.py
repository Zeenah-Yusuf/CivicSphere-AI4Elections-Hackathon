from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/v1/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_ask_validation():
    assert client.post("/v1/ask", json={"text": "", "language": "en"}).status_code == 422
    assert client.post("/v1/ask", json={"text": "hi", "language": "xx"}).status_code == 422


def test_admin_requires_key():
    assert client.post("/v1/result/scan").status_code in (401, 503)

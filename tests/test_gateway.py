import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from pii_gateway import main

REAL_ASYNC_CLIENT = httpx.AsyncClient

SECRETS = ("S1234567D", "91234567", "a@b.com")
PAYLOAD = {
    "model": "test",
    "messages": [
        {"role": "user", "content": "Id S1234567D, call 91234567, mail a@b.com"}
    ],
}


def make_fake_backend(received):
    fake = FastAPI()

    @fake.post("/v1/chat/completions")
    async def chat(body: dict):
        received.append(body)
        text = body["messages"][-1]["content"]
        return {
            "choices": [{"message": {"role": "assistant", "content": f"Echo: {text}"}}]
        }

    return fake


@pytest.fixture
def gateway(monkeypatch, tmp_path):
    received = []
    fake = make_fake_backend(received)
    log_file = tmp_path / "audit.log"

    def factory(*args, **kwargs):
        return REAL_ASYNC_CLIENT(
            transport=httpx.ASGITransport(app=fake), base_url="http://fake"
        )

    monkeypatch.setattr(main.httpx, "AsyncClient", factory)
    monkeypatch.setenv("BASE_URL", "http://fake/v1")
    monkeypatch.setenv("API_KEY", "test")
    monkeypatch.setenv("AUDIT_LOG", str(log_file))
    return TestClient(main.app), received, log_file


def test_backend_never_sees_pii(gateway):
    client, received, _ = gateway
    response = client.post("/v1/chat/completions", json=PAYLOAD)
    assert response.status_code == 200

    sent = str(received)
    for secret in SECRETS:
        assert secret not in sent
    assert "[NRIC_1]" in sent


def test_response_is_restored(gateway):
    client, _, _ = gateway
    response = client.post("/v1/chat/completions", json=PAYLOAD)
    content = response.json()["choices"][0]["message"]["content"]
    for secret in SECRETS:
        assert secret in content


def test_audit_log_has_no_pii(gateway):
    client, _, log_file = gateway
    client.post("/v1/chat/completions", json=PAYLOAD)
    content = log_file.read_text(encoding="utf-8")
    for secret in SECRETS:
        assert secret not in content
    assert '"status": "ok"' in content


def test_fails_closed_when_masking_breaks(gateway, monkeypatch):
    client, received, _ = gateway

    def boom(text):
        raise RuntimeError("detector crashed")

    monkeypatch.setattr(main, "find_pii", boom)
    response = client.post("/v1/chat/completions", json=PAYLOAD)
    assert response.status_code == 500
    assert received == []


def test_backend_error_returns_502(gateway, monkeypatch):
    client, _, log_file = gateway

    def failing_factory(*args, **kwargs):
        return REAL_ASYNC_CLIENT(
            transport=httpx.MockTransport(lambda request: httpx.Response(500)),
            base_url="http://fake",
        )

    monkeypatch.setattr(main.httpx, "AsyncClient", failing_factory)
    response = client.post("/v1/chat/completions", json=PAYLOAD)
    assert response.status_code == 502
    assert '"status": "backend_error"' in log_file.read_text(encoding="utf-8")


def test_health(gateway):
    client, _, _ = gateway
    assert client.get("/health").json() == {"status": "ok"}

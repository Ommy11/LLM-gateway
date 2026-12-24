import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.providers.mock import MockProvider
from app.services.router import PROVIDERS

BODY = {"model": "fast", "messages": [{"role": "user", "content": "hello"}]}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://u:p@127.0.0.1:5432/db")
    monkeypatch.setenv("REDIS_URL", "redis://127.0.0.1:6379/0")
    with TestClient(app) as c:
        yield c


def test_completion(client):
    res = client.post("/v1/chat/completions", json=BODY)
    assert res.status_code == 200
    assert res.json()["choices"][0]["message"]["content"] == "Mock reply to: hello"


@pytest.mark.parametrize("change,status", [
    ({"model": "nope"}, 404),
    ({"stream": True}, 400),
    ({"messages": []}, 422),
])
def test_bad_requests(client, change, status):
    assert client.post("/v1/chat/completions", json=BODY | change).status_code == status


def test_provider_failure(client, monkeypatch):
    monkeypatch.setitem(PROVIDERS, "mock", MockProvider(fail=True))
    assert client.post("/v1/chat/completions", json=BODY).status_code == 503
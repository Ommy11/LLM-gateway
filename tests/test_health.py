import pytest
from fastapi.testclient import TestClient

from app.api import health
from app.main import app


async def ok(request):
    pass


async def broken(request):
    raise ConnectionError


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://gateway:gateway@127.0.0.1:5432/gateway")
    monkeypatch.setenv("REDIS_URL", "redis://127.0.0.1:6379/0")
    with TestClient(app) as c:
        yield c


def test_live(client):
    assert client.get("/health/live").status_code == 200


@pytest.mark.parametrize("redis_probe,status", [(ok, 200), (broken, 503)])
def test_ready(client, monkeypatch, redis_probe, status):
    monkeypatch.setattr(health, "_postgres", ok)
    monkeypatch.setattr(health, "_redis", redis_probe)
    assert client.get("/health/ready").status_code == status
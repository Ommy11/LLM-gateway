import asyncio
import logging

from fastapi import APIRouter, Request, Response
from sqlalchemy import text

router = APIRouter(prefix="/health", tags=["health"])
log = logging.getLogger(__name__)


@router.get("/live")
async def live() -> dict:
    return {"status": "ok"}


async def _postgres(request: Request) -> None:
    async with request.app.state.engine.connect() as conn:
        await conn.execute(text("SELECT 1"))


async def _redis(request: Request) -> None:
    await request.app.state.redis.ping()


@router.get("/ready")
async def ready(request: Request, response: Response) -> dict:
    timeout = request.app.state.settings.health_timeout_seconds

    async def check(name: str, probe) -> tuple[str, str]:
        try:
            await asyncio.wait_for(probe(request), timeout)
            return name, "ok"
        except Exception:
            log.warning("readiness check failed: %s", name, exc_info=True)
            return name, "failed"

    checks = dict(await asyncio.gather(check("postgres", _postgres), check("redis", _redis)))
    healthy = all(v == "ok" for v in checks.values())
    response.status_code = 200 if healthy else 503
    return {"status": "ok" if healthy else "unavailable", "checks": checks}
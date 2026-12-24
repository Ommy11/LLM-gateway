import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import create_async_engine

from app.api import chat, health
from app.core.config import get_settings
from app.core.logging import request_id, setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    setup_logging(settings.log_level)
    app.state.settings = settings
    app.state.engine = create_async_engine(settings.database_url, pool_pre_ping=True)
    app.state.redis = Redis.from_url(settings.redis_url)
    yield
    await app.state.redis.aclose()
    await app.state.engine.dispose()


app = FastAPI(title="LLM Gateway", version="0.1.0", lifespan=lifespan)
app.include_router(health.router)
app.include_router(chat.router)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    rid = uuid.uuid4().hex
    token = request_id.set(rid)
    try:
        response = await call_next(request)
    finally:
        request_id.reset(token)
    response.headers["X-Request-ID"] = rid
    return response
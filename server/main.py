"""Точка входа серверного приложения (FastAPI)."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import RedirectResponse

from api.routes import router
from db.database import init_db
from logs.logger import setup_logger

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

logger = setup_logger(__name__)

HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))
CLIENT_ORIGIN = os.getenv("CLIENT_ORIGIN", "https://localhost:8000")
SSL_CERTFILE = os.getenv("SSL_CERTFILE") or None
SSL_KEYFILE = os.getenv("SSL_KEYFILE") or None
FORCE_HTTPS = os.getenv("FORCE_HTTPS", "false").lower() in ("1", "true", "yes")


class HTTPSRedirectMiddleware(BaseHTTPMiddleware):
    """Перенаправление HTTP → HTTPS при включённом FORCE_HTTPS."""

    async def dispatch(self, request: Request, call_next):
        if FORCE_HTTPS and request.url.scheme == "http":
            url = request.url.replace(scheme="https")
            return RedirectResponse(url=str(url), status_code=307)
        response = await call_next(request)
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = "max-age=28800; includeSubDomains"
        return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    logger.info("Таблицы БД проверены/созданы")
    yield


app = FastAPI(
    title="Encoding API",
    version="1.0.0",
    description="REST API: Хаффман, Шеннон–Фано, Хэмминг",
    lifespan=lifespan,
)

if FORCE_HTTPS:
    app.add_middleware(HTTPSRedirectMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in CLIENT_ORIGIN.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    ssl_kwargs = {}
    if SSL_CERTFILE and SSL_KEYFILE:
        ssl_kwargs["ssl_certfile"] = SSL_CERTFILE
        ssl_kwargs["ssl_keyfile"] = SSL_KEYFILE
        logger.info("Запуск с SSL: %s", SSL_CERTFILE)

    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=True,
        **ssl_kwargs,
    )

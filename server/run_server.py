"""Точка входа для production и PyInstaller (.exe)."""

from bootstrap import bootstrap

bootstrap()

import os

import uvicorn

from main import app
from logs.logger import setup_logger

logger = setup_logger(__name__)

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
SSL_CERTFILE = os.getenv("SSL_CERTFILE") or None
SSL_KEYFILE = os.getenv("SSL_KEYFILE") or None


def main() -> None:
    ssl_kwargs: dict = {}
    if SSL_CERTFILE and SSL_KEYFILE:
        ssl_kwargs["ssl_certfile"] = SSL_CERTFILE
        ssl_kwargs["ssl_keyfile"] = SSL_KEYFILE
        logger.info("HTTPS: %s, %s", SSL_CERTFILE, SSL_KEYFILE)
    else:
        logger.info("HTTP (без SSL). Задайте SSL_CERTFILE и SSL_KEYFILE в .env для HTTPS.")

    logger.info("Сервер: %s:%s", HOST, PORT)
    uvicorn.run(
        app,
        host=HOST,
        port=PORT,
        log_level="info",
        **ssl_kwargs,
    )


if __name__ == "__main__":
    main()

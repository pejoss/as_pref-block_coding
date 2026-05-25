"""Точка входа серверного приложения."""

from fastapi import FastAPI

from api.routes import router
from logs.logger import setup_logger

logger = setup_logger(__name__)

app = FastAPI(title="Encoding API", version="0.1.0")
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

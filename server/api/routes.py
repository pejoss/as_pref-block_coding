"""Маршруты REST API."""

from fastapi import APIRouter

from api import schemas

router = APIRouter(prefix="/api/v1")


@router.post("/encode", response_model=schemas.EncodeResponse)
def encode(payload: schemas.EncodeRequest) -> schemas.EncodeResponse:
    """Кодирование текста (заглушка)."""
    return schemas.EncodeResponse(encoded="", metadata={"method": payload.method})


@router.post("/decode", response_model=schemas.DecodeResponse)
def decode(payload: schemas.DecodeRequest) -> schemas.DecodeResponse:
    """Декодирование (заглушка)."""
    return schemas.DecodeResponse(text="")

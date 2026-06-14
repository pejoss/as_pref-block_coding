"""Pydantic v2 — схемы запросов и ответов API."""

from typing import Any

from pydantic import BaseModel, Field, field_validator


# --- Auth ---


class RegisterRequest(BaseModel):
    login: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)


class RegisterResponse(BaseModel):
    id: int
    login: str
    message: str = "регистрация успешна"


class LoginRequest(BaseModel):
    login: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    token: str


# --- Huffman / Shannon ---


class EncodeTextRequest(BaseModel):
    text: str = Field(..., min_length=1)
    block_size: int | None = Field(default=None, ge=2)


class EncodeTextResponse(BaseModel):
    encoded: str
    table: dict[str, str]
    report: str
    stats: dict[str, Any]


class DecodeTextRequest(BaseModel):
    encoded: str = Field(..., min_length=1)
    table: dict[str, str] = Field(..., min_length=1)
    block_size: int | None = Field(default=None, ge=2)


class DecodeTextResponse(BaseModel):
    text: str


# --- Hamming ---


class HammingEncodeRequest(BaseModel):
    bits: str = Field(..., min_length=1)

    @field_validator("bits")
    @classmethod
    def validate_binary(cls, value: str) -> str:
        if not set(value) <= {"0", "1"}:
            raise ValueError("Поле bits должно содержать только 0 и 1")
        return value


class HammingEncodeResponse(BaseModel):
    encoded: str
    data_len: int


class HammingDecodeRequest(BaseModel):
    encoded: str = Field(..., min_length=1)
    data_len: int | None = Field(default=None, ge=1)

    @field_validator("encoded")
    @classmethod
    def validate_binary(cls, value: str) -> str:
        if not set(value) <= {"0", "1"}:
            raise ValueError("Поле encoded должно содержать только 0 и 1")
        return value


class HammingDecodeResponse(BaseModel):
    corrected: str
    data_bits: str
    had_error: bool
    error_corrected: bool
    error_count: int = Field(ge=0, le=2)
    error_position: int | None = None

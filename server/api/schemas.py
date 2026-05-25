"""Pydantic-схемы запросов и ответов API."""

from pydantic import BaseModel, Field


class EncodeRequest(BaseModel):
    text: str = Field(..., min_length=1)
    method: str = Field(..., pattern="^(huffman|shannon_fano|hamming)$")


class EncodeResponse(BaseModel):
    encoded: str
    metadata: dict


class DecodeRequest(BaseModel):
    encoded: str
    method: str
    metadata: dict


class DecodeResponse(BaseModel):
    text: str


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str = Field(..., min_length=6)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

"""Маршруты REST API."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from algorithms import hamming as hamming_alg
from algorithms import huffman as huffman_alg
from algorithms import shannon_fano as shannon_alg
from api import schemas
from api.deps import get_current_user_id
from auth.jwt_handler import create_token
from auth.password_hash import hash_password, verify_password
from db.database import get_db
from db.repository import create_user, get_user_by_login
from logs.logger import log_action

auth_router = APIRouter(prefix="/auth", tags=["auth"])
encode_router = APIRouter(prefix="/encode", tags=["encode"])
decode_router = APIRouter(prefix="/decode", tags=["decode"])


def _validation_error(exc: ValueError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=str(exc),
    )


@auth_router.post(
    "/register",
    response_model=schemas.RegisterResponse,
    summary="Регистрация",
)
async def register(
    payload: schemas.RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> schemas.RegisterResponse:
    existing = await get_user_by_login(db, payload.login)
    if existing is not None:
        await log_action(db, None, "register", "error")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким логином уже существует",
        )

    try:
        user = await create_user(
            db,
            login=payload.login,
            password_hash=hash_password(payload.password),
        )
    except IntegrityError:
        await db.rollback()
        await log_action(db, None, "register", "error")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким логином уже существует",
        ) from None

    await log_action(db, user.id, "register", "success")
    return schemas.RegisterResponse(id=user.id, login=user.login)


@auth_router.post(
    "/login",
    response_model=schemas.LoginResponse,
    summary="Авторизация",
)
async def login(
    payload: schemas.LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> schemas.LoginResponse:
    user = await get_user_by_login(db, payload.login)
    if user is None or not verify_password(payload.password, user.password_hash):
        await log_action(db, user.id if user else None, "login", "error")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
        )

    token = create_token(user.id)
    await log_action(db, user.id, "login", "success")
    return schemas.LoginResponse(token=token)


@encode_router.post("/huffman", response_model=schemas.EncodeTextResponse)
async def encode_huffman_route(
    payload: schemas.EncodeTextRequest,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> schemas.EncodeTextResponse:
    try:
        result = huffman_alg.encode_huffman(payload.text)
    except ValueError as exc:
        await log_action(db, user_id, "encode/huffman", "error")
        raise _validation_error(exc) from exc

    await log_action(db, user_id, "encode/huffman", "success")
    return schemas.EncodeTextResponse(**result)


@encode_router.post("/shannon", response_model=schemas.EncodeTextResponse)
async def encode_shannon_route(
    payload: schemas.EncodeTextRequest,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> schemas.EncodeTextResponse:
    try:
        result = shannon_alg.encode_shannon(payload.text, block_size=payload.block_size)
    except ValueError as exc:
        await log_action(db, user_id, "encode/shannon", "error")
        raise _validation_error(exc) from exc

    await log_action(db, user_id, "encode/shannon", "success")
    return schemas.EncodeTextResponse(**result)


@encode_router.post("/hamming", response_model=schemas.HammingEncodeResponse)
async def encode_hamming_route(
    payload: schemas.HammingEncodeRequest,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> schemas.HammingEncodeResponse:
    try:
        encoded = hamming_alg.encode_hamming(payload.bits)
    except ValueError as exc:
        await log_action(db, user_id, "encode/hamming", "error")
        raise _validation_error(exc) from exc

    await log_action(db, user_id, "encode/hamming", "success")
    return schemas.HammingEncodeResponse(encoded=encoded, data_len=len(payload.bits))


@decode_router.post("/huffman", response_model=schemas.DecodeTextResponse)
async def decode_huffman_route(
    payload: schemas.DecodeTextRequest,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> schemas.DecodeTextResponse:
    try:
        text = huffman_alg.decode_huffman(payload.encoded, payload.table)
    except ValueError as exc:
        await log_action(db, user_id, "decode/huffman", "error")
        raise _validation_error(exc) from exc

    await log_action(db, user_id, "decode/huffman", "success")
    return schemas.DecodeTextResponse(text=text)


@decode_router.post("/shannon", response_model=schemas.DecodeTextResponse)
async def decode_shannon_route(
    payload: schemas.DecodeTextRequest,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> schemas.DecodeTextResponse:
    try:
        text = shannon_alg.decode_shannon(
            payload.encoded,
            payload.table,
            block_size=payload.block_size,
        )
    except ValueError as exc:
        await log_action(db, user_id, "decode/shannon", "error")
        raise _validation_error(exc) from exc

    await log_action(db, user_id, "decode/shannon", "success")
    return schemas.DecodeTextResponse(text=text)


@decode_router.post("/hamming", response_model=schemas.HammingDecodeResponse)
async def decode_hamming_route(
    payload: schemas.HammingDecodeRequest,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> schemas.HammingDecodeResponse:
    try:
        result = hamming_alg.decode_hamming(payload.encoded, payload.data_len)
    except ValueError as exc:
        await log_action(db, user_id, "decode/hamming", "error")
        raise _validation_error(exc) from exc

    await log_action(db, user_id, "decode/hamming", "success")
    return schemas.HammingDecodeResponse(**result)


router = APIRouter()
router.include_router(auth_router)
router.include_router(encode_router)
router.include_router(decode_router)

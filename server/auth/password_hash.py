"""Хеширование паролей (SHA-256 + соль)."""

import hashlib
from uuid import uuid4


def hash_password(password: str) -> str:
    salt = uuid4().hex
    digest = hashlib.sha256(f"{salt}{password}".encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected = stored.split("$", 1)
    except ValueError:
        return False
    digest = hashlib.sha256(f"{salt}{password}".encode("utf-8")).hexdigest()
    return digest == expected

#!/usr/bin/env python3
"""
Проверка безопасности API (запущенный сервер).

Пример:
  cd server
  .\\.venv\\Scripts\\Activate.ps1
  python main.py

  # другой терминал, из корня репозитория:
  python scripts/security_test.py

Переменные окружения:
  SECURITY_BASE_URL   — по умолчанию https://localhost:8000
  SECURITY_VERIFY_SSL — false (самоподписанный сертификат)
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import uuid

import httpx

BASE_URL = os.getenv("SECURITY_BASE_URL", "https://localhost:8000").rstrip("/")
VERIFY_SSL = os.getenv("SECURITY_VERIFY_SSL", "false").lower() in ("1", "true", "yes")

SQL_INJECTION_PAYLOADS = [
    "admin' OR '1'='1",
    "'; DROP TABLE users; --",
    "1; SELECT * FROM users",
]

XSS_PAYLOADS = [
    "<script>alert('xss')</script>",
    "абв<script>alert(1)</script>где",
    "<img src=x onerror=alert(1)>",
]


def ok(name: str) -> None:
    print(f"[OK] {name}")


def fail(name: str, detail: str) -> None:
    print(f"[FAIL] {name}: {detail}")


async def main() -> int:
    errors = 0

    async with httpx.AsyncClient(
        base_url=BASE_URL,
        verify=VERIFY_SSL,
        timeout=30.0,
    ) as client:
        print(f"=== Security tests: {BASE_URL} ===\n")

        # 1. /encode/huffman без токена → 401
        r = await client.post("/encode/huffman", json={"text": "абвг"})
        if r.status_code == 401:
            ok("encode/huffman без токена → 401")
        else:
            fail("encode/huffman без токена", f"ожидался 401, получен {r.status_code}: {r.text}")
            errors += 1

        # 2. SQL-инъекция в логине → 401 или 422, не 500
        for payload in SQL_INJECTION_PAYLOADS:
            r = await client.post(
                "/auth/login",
                json={"login": payload, "password": "wrong"},
            )
            if r.status_code in (401, 422) and r.status_code != 500:
                ok(f"SQL-injection login ({payload[:24]}...) → {r.status_code}")
            else:
                fail("SQL-injection login", f"{payload!r} → {r.status_code}: {r.text}")
                errors += 1

        # 3. XSS в теле encode — JSON-ответ, без <script> в теле
        login = f"sec_{uuid.uuid4().hex[:8]}"
        password = "testpass123"
        r = await client.post("/auth/register", json={"login": login, "password": password})
        if r.status_code != 200:
            fail("register for xss test", f"{r.status_code} {r.text}")
            return 1

        r = await client.post("/auth/login", json={"login": login, "password": password})
        token = r.json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        for payload in XSS_PAYLOADS:
            r = await client.post("/encode/huffman", json={"text": payload}, headers=headers)
            if r.status_code not in (200, 422):
                fail("XSS encode", f"{payload!r} → {r.status_code}: {r.text}")
                errors += 1
                continue
            if "<script>" in r.text.lower():
                fail("XSS encode", f"ответ содержит <script>: {r.text[:200]}")
                errors += 1
                continue
            if not r.headers.get("content-type", "").startswith("application/json"):
                fail("XSS encode", f"не JSON content-type: {r.headers.get('content-type')}")
                errors += 1
                continue
            ok(f"XSS encode ({payload[:28]}...) → {r.status_code}, JSON без <script>")

    print()
    if errors:
        print(f"Итог: {errors} ошибок")
        return 1
    print("Итог: все проверки пройдены")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "server"))
    raise SystemExit(asyncio.run(main()))

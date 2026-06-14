#!/usr/bin/env python3
"""
Автоматическая проверка сценария шага 5.3 (аналог ручного теста клиента).
Запуск: из папки server с установленными зависимостями:
  python ../scripts/integration_test.py
"""

from __future__ import annotations

import asyncio
import os
import sys
import uuid

import httpx

BASE_URL = os.getenv("INTEGRATION_BASE_URL", "https://localhost:8000")
VERIFY_SSL = os.getenv("INTEGRATION_VERIFY_SSL", "false").lower() in ("1", "true", "yes")


async def main() -> int:
    login = f"test_{uuid.uuid4().hex[:8]}"
    password = "testpass123"

    async with httpx.AsyncClient(
        base_url=BASE_URL.rstrip("/"),
        verify=VERIFY_SSL,
        timeout=30.0,
    ) as client:
        print(f"=== Интеграция: {BASE_URL} ===\n")

        # Регистрация
        r = await client.post("/auth/register", json={"login": login, "password": password})
        assert r.status_code == 200, f"register: {r.status_code} {r.text}"
        print(f"[OK] register: {login}")

        # Логин
        r = await client.post("/auth/login", json={"login": login, "password": password})
        assert r.status_code == 200, f"login: {r.status_code} {r.text}"
        token = r.json()["token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("[OK] login, token received")

        text = "Привет"

        # Хаффман
        r = await client.post("/encode/huffman", json={"text": text}, headers=headers)
        assert r.status_code == 200, r.text
        data = r.json()
        encoded, table = data["encoded"], data["table"]
        print(f"[OK] encode/huffman: {encoded[:40]}...")

        r = await client.post(
            "/decode/huffman",
            json={"encoded": encoded, "table": table},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        assert r.json()["text"] == text
        print("[OK] decode/huffman")

        # Шеннон-Фано
        r = await client.post("/encode/shannon", json={"text": text}, headers=headers)
        assert r.status_code == 200, r.text
        data = r.json()
        encoded, table = data["encoded"], data["table"]
        print(f"[OK] encode/shannon: {encoded[:40]}...")

        r = await client.post(
            "/decode/shannon",
            json={"encoded": encoded, "table": table},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        assert r.json()["text"] == text
        print("[OK] decode/shannon")

        # Шеннон-Фано (блочное)
        block_text = "абрабра"
        block_size = 2
        r = await client.post(
            "/encode/shannon",
            json={"text": block_text, "block_size": block_size},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        data = r.json()
        encoded, table = data["encoded"], data["table"]
        assert data["stats"]["block_size"] == block_size
        print(f"[OK] encode/shannon block k={block_size}: {encoded[:40]}...")

        r = await client.post(
            "/decode/shannon",
            json={"encoded": encoded, "table": table, "block_size": block_size},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        assert r.json()["text"] == block_text
        print("[OK] decode/shannon block")

        # Хэмминг + искусственная ошибка
        bits = "1011001"
        r = await client.post("/encode/hamming", json={"bits": bits}, headers=headers)
        assert r.status_code == 200, r.text
        codeword = r.json()["encoded"]
        print(f"[OK] encode/hamming: {codeword}")

        corrupted = list(codeword)
        corrupted[4] = "1" if corrupted[4] == "0" else "0"
        corrupted_str = "".join(corrupted)

        r = await client.post(
            "/decode/hamming",
            json={"encoded": corrupted_str, "data_len": len(bits)},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        result = r.json()
        assert result["had_error"] is True, result
        assert result["error_corrected"] is True, result
        assert result["error_count"] == 1, result
        assert result["data_bits"] == bits, result
        print(f"[OK] decode/hamming with error correction: {result}")

        corrupted2 = list(codeword)
        corrupted2[2] = "1" if corrupted2[2] == "0" else "0"
        corrupted2[6] = "1" if corrupted2[6] == "0" else "0"
        r = await client.post(
            "/decode/hamming",
            json={"encoded": "".join(corrupted2), "data_len": len(bits)},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        result2 = r.json()
        assert result2["error_count"] == 2, result2
        assert result2["error_corrected"] is False, result2
        print(f"[OK] decode/hamming double error detected: {result2}")

        r = await client.post(
            "/decode/hamming",
            json={"encoded": codeword, "data_len": len(bits)},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        assert r.json()["data_bits"] == bits
        assert r.json()["had_error"] is False
        print("[OK] decode/hamming without error")

        print("\n=== Все API-проверки пройдены ===")
        print("Проверьте таблицу logs в PostgreSQL (см. scripts/check_logs.ps1)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(asyncio.run(main()))
    except httpx.ConnectError as exc:
        print(f"Не удалось подключиться к {BASE_URL}: {exc}", file=sys.stderr)
        print("Запустите сервер: .\\scripts\\start_server_ssl.ps1", file=sys.stderr)
        raise SystemExit(1) from exc
    except AssertionError as exc:
        print(f"Проверка не пройдена: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

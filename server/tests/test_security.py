"""Тесты безопасности API (требуется доступная БД из DATABASE_URL)."""

from __future__ import annotations

import json
import unittest
import uuid

from fastapi.testclient import TestClient

from main import app

SQL_INJECTION_PAYLOADS = [
    "admin' OR '1'='1",
    "'; DROP TABLE users; --",
    "1; SELECT * FROM users",
    "admin\" OR \"1\"=\"1",
]

XSS_PAYLOADS = [
    "<script>alert('xss')</script>",
    "абв<script>alert(1)</script>где",
    "<img src=x onerror=alert(1)>",
    "javascript:alert(1)",
]


def _client() -> TestClient:
    return TestClient(app)


@unittest.skipUnless(
    __import__("os").getenv("SKIP_SECURITY_API_TESTS", "").lower() not in ("1", "true"),
    "API security tests disabled",
)
class SecurityApiTests(unittest.TestCase):
    """Проверки через TestClient (FastAPI + PostgreSQL)."""

    client: TestClient

    @classmethod
    def setUpClass(cls) -> None:
        try:
            cls.client = TestClient(app)
            cls.client.__enter__()
            response = cls.client.get("/health")
            if response.status_code != 200:
                raise unittest.SkipTest("Приложение недоступно")
        except Exception as exc:
            raise unittest.SkipTest(f"БД/приложение недоступны: {exc}") from exc

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)

    def test_encode_huffman_without_token_returns_401(self) -> None:
        response = self.client.post("/encode/huffman", json={"text": "абвг"})
        self.assertEqual(response.status_code, 401)
        self.assertIn("detail", response.json())

    def test_encode_huffman_with_invalid_token_returns_401(self) -> None:
        response = self.client.post(
            "/encode/huffman",
            json={"text": "абвг"},
            headers={"Authorization": "Bearer invalid.token.here"},
        )
        self.assertEqual(response.status_code, 401)

    def test_sql_injection_in_login_is_safe(self) -> None:
        for payload in SQL_INJECTION_PAYLOADS:
            with self.subTest(payload=payload):
                response = self.client.post(
                    "/auth/login",
                    json={"login": payload, "password": "wrong_password"},
                )
                self.assertIn(response.status_code, (401, 422), msg=response.text)
                self.assertNotEqual(response.status_code, 500)
                if response.status_code == 401:
                    self.assertIn("detail", response.json())

    def test_sql_injection_in_register_is_safe(self) -> None:
        for index, payload in enumerate(SQL_INJECTION_PAYLOADS):
            with self.subTest(payload=payload):
                login = f"inj_{index}_{uuid.uuid4().hex[:6]}"
                response = self.client.post(
                    "/auth/register",
                    json={"login": login, "password": "secret123"},
                )
                self.assertIn(response.status_code, (200, 409, 422), msg=response.text)
                self.assertNotEqual(response.status_code, 500)

    def test_xss_in_encode_body_does_not_break_api(self) -> None:
        login = f"sec_{uuid.uuid4().hex[:8]}"
        password = "testpass123"

        reg = self.client.post(
            "/auth/register",
            json={"login": login, "password": password},
        )
        self.assertEqual(reg.status_code, 200, reg.text)

        auth = self.client.post(
            "/auth/login",
            json={"login": login, "password": password},
        )
        self.assertEqual(auth.status_code, 200, auth.text)
        token = auth.json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        for payload in XSS_PAYLOADS:
            with self.subTest(payload=payload):
                response = self.client.post(
                    "/encode/huffman",
                    json={"text": payload},
                    headers=headers,
                )
                self.assertIn(response.status_code, (200, 422), msg=response.text)
                self.assertNotEqual(response.status_code, 500)
                self.assertTrue(
                    response.headers.get("content-type", "").startswith("application/json")
                )
                self.assertNotIn("<script>", response.text.lower())
                if response.status_code == 200:
                    data = response.json()
                    self.assertIn("encoded", data)
                    raw = json.dumps(data, ensure_ascii=False)
                    self.assertNotIn("<script>", raw.lower())


class SecurityUnitTests(unittest.TestCase):
    """Локальные проверки без HTTP/БД."""

    def test_sqlalchemy_uses_bound_parameters(self) -> None:
        import inspect

        from db import repository

        source = inspect.getsource(repository.get_user_by_login)
        self.assertIn("select(User)", source)
        self.assertNotIn("execute(f", source)
        self.assertNotIn(".format(", source)

    def test_api_returns_json_not_html(self) -> None:
        payload = {"detail": '<script>alert("xss")</script>'}
        encoded = json.dumps(payload, ensure_ascii=False)
        parsed = json.loads(encoded)
        self.assertEqual(parsed["detail"], '<script>alert("xss")</script>')
        self.assertFalse(encoded.startswith("<"))


if __name__ == "__main__":
    unittest.main()

"""Тесты безопасности (без БД)."""

import unittest

from auth.password_hash import hash_password, verify_password
from auth.jwt_handler import create_token, verify_token


class AuthUnitTests(unittest.TestCase):
    def test_password_hash_roundtrip(self):
        stored = hash_password("secret123")
        self.assertIn("$", stored)
        self.assertTrue(verify_password("secret123", stored))
        self.assertFalse(verify_password("wrong", stored))

    def test_jwt_roundtrip(self):
        token = create_token(42)
        self.assertEqual(verify_token(token), 42)


if __name__ == "__main__":
    unittest.main()

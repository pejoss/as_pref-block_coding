"""Запуск тестов без pytest: python tests/run_tests_unittest.py"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests import test_algorithms, test_auth, test_security  # noqa: E402


def main() -> int:
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromModule(test_algorithms))
    suite.addTests(loader.loadTestsFromModule(test_auth))
    suite.addTests(loader.loadTestsFromModule(test_security))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())

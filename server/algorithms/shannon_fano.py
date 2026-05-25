"""Префиксное кодирование методом Шеннона–Фано."""


def encode(text: str) -> tuple[str, dict]:
    """Закодировать текст. Реализация — на следующих шагах."""
    raise NotImplementedError


def decode(bits: str, codes: dict) -> str:
    """Декодировать битовую строку."""
    raise NotImplementedError

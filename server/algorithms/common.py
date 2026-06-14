"""Общая валидация и подготовка текста для алгоритмов."""

import re

LETTER_OR_SPACE_RE = re.compile(r"[А-Яа-яЁё ]")
BINARY_RE = re.compile(r"^[01]+$")

TEXT_MIN_LEN = 2
TEXT_MAX_LEN = 30_000
BITS_MIN_LEN = 1
BITS_MAX_LEN = 30_000


def symbol_display_name(ch: str) -> str:
    if ch == " ":
        return "Пробел"
    return ch.upper()


def normalize_encoding_text(text: str) -> str:
    """
    Оставляет только русские буквы и пробелы.
    Прочие символы (латиница, цифры, знаки препинания) игнорируются.
    """
    if not isinstance(text, str):
        raise ValueError("Текст должен быть строкой")

    normalized = "".join(LETTER_OR_SPACE_RE.findall(text)).strip()
    if not normalized:
        raise ValueError(
            "После обработки текст не содержит русских букв и пробелов. "
            "Проверьте содержимое файла."
        )
    if len(normalized) < TEXT_MIN_LEN:
        raise ValueError(
            f"Длина текста после обработки должна быть от {TEXT_MIN_LEN} "
            f"до {TEXT_MAX_LEN} символов (буквы и пробелы)"
        )
    if len(normalized) > TEXT_MAX_LEN:
        raise ValueError(
            f"Длина текста после обработки должна быть от {TEXT_MIN_LEN} "
            f"до {TEXT_MAX_LEN} символов (буквы и пробелы)"
        )

    letter_count = sum(1 for ch in normalized if ch != " ")
    if letter_count == 0:
        raise ValueError("Текст должен содержать хотя бы одну русскую букву")

    return normalized


def validate_russian_text(text: str) -> str:
    return normalize_encoding_text(text)


def validate_binary_bits(bits: str) -> str:
    if not isinstance(bits, str):
        raise ValueError("Битовая строка должна быть строкой")
    if len(bits) < BITS_MIN_LEN:
        raise ValueError("Битовая строка не может быть пустой")
    if len(bits) > BITS_MAX_LEN:
        raise ValueError(f"Длина битовой строки не может превышать {BITS_MAX_LEN}")
    if not BINARY_RE.match(bits):
        raise ValueError("Битовая строка может содержать только символы 0 и 1")
    return bits


def char_frequencies(text: str) -> list[tuple[str, int]]:
    freq: dict[str, int] = {}
    for ch in text:
        freq[ch] = freq.get(ch, 0) + 1
    return sorted(freq.items(), key=lambda item: (-item[1], item[0]))


def split_into_blocks(text: str, block_size: int) -> list[str]:
    if block_size < 2:
        raise ValueError("Размер блока для блочного кодирования должен быть не менее 2")
    if block_size > len(text):
        raise ValueError(
            f"Размер блока ({block_size}) не может превышать длину текста ({len(text)})"
        )

    blocks: list[str] = []
    for index in range(0, len(text), block_size):
        chunk = text[index : index + block_size]
        if len(chunk) < block_size:
            chunk = chunk.ljust(block_size)
        blocks.append(chunk)
    return blocks


def block_frequencies(text: str, block_size: int) -> list[tuple[str, int]]:
    freq: dict[str, int] = {}
    for block in split_into_blocks(text, block_size):
        freq[block] = freq.get(block, 0) + 1
    return sorted(freq.items(), key=lambda item: (-item[1], item[0]))

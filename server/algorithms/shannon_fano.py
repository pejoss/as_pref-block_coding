"""Префиксное кодирование методом Шеннона–Фано."""

from __future__ import annotations

from algorithms.common import block_frequencies, char_frequencies, normalize_encoding_text, split_into_blocks
from algorithms.statistics import build_encoding_report

SymbolProb = tuple[str, int, float]


def _with_probabilities(items: list[tuple[str, int]]) -> list[SymbolProb]:
    total = sum(freq for _, freq in items)
    return [(symbol, freq, freq / total) for symbol, freq in items]


def find_split_index(symbols_with_probs: list[SymbolProb]) -> int:
    total_freq = sum(freq for _, freq, _ in symbols_with_probs)
    half_freq = total_freq / 2

    current_sum = 0
    split_index = 1
    min_diff = float("inf")

    for i, (_, freq, _) in enumerate(symbols_with_probs):
        current_sum += freq
        diff = abs(current_sum - half_freq)
        if diff < min_diff:
            min_diff = diff
            split_index = i + 1

    if split_index >= len(symbols_with_probs):
        split_index = len(symbols_with_probs) - 1
    if split_index < 1:
        split_index = 1

    return split_index


def _split_assign(
    symbols_with_probs: list[SymbolProb],
    prefix: str,
    codes: dict[str, str],
) -> None:
    if len(symbols_with_probs) == 1:
        symbol = symbols_with_probs[0][0]
        codes[symbol] = prefix if prefix else "0"
        return

    split_index = find_split_index(symbols_with_probs)
    left = symbols_with_probs[:split_index]
    right = symbols_with_probs[split_index:]

    _split_assign(left, prefix + "0", codes)
    _split_assign(right, prefix + "1", codes)


def _build_table_from_frequencies(freq_items: list[tuple[str, int]]) -> dict[str, str]:
    symbols = _with_probabilities(freq_items)
    codes: dict[str, str] = {}
    _split_assign(symbols, "", codes)
    return codes


def build_shannon_fano_table(text: str) -> dict[str, str]:
    """Построить таблицу кодов Шеннона–Фано (посимвольное кодирование)."""
    text = normalize_encoding_text(text)
    return _build_table_from_frequencies(char_frequencies(text))


def build_shannon_fano_block_table(text: str, block_size: int) -> dict[str, str]:
    """Построить таблицу кодов Шеннона–Фано для блоков фиксированной длины."""
    text = normalize_encoding_text(text)
    return _build_table_from_frequencies(block_frequencies(text, block_size))


def encode_shannon(text: str, block_size: int | None = None) -> dict:
    text = normalize_encoding_text(text)

    if block_size is None or block_size == 1:
        table = build_shannon_fano_table(text)
        encoded = "".join(table[ch] for ch in text)
        method_name = "ШЕННОНА–ФАНО"
    else:
        table = build_shannon_fano_block_table(text, block_size)
        blocks = split_into_blocks(text, block_size)
        encoded = "".join(table[block] for block in blocks)
        method_name = f"ШЕННОНА–ФАНО (блочное, k={block_size})"

    original_bits = len(text) * 8
    encoded_bits = len(encoded)
    compression_ratio = encoded_bits / original_bits if original_bits else 0.0
    report = build_encoding_report(
        method_name,
        text,
        table,
        encoded,
        block_size=None if block_size in (None, 1) else block_size,
    )

    return {
        "encoded": encoded,
        "table": table,
        "report": report,
        "stats": {
            "original_bits": original_bits,
            "encoded_bits": encoded_bits,
            "compression_ratio": round(compression_ratio, 6),
            "block_size": block_size if block_size not in (None, 1) else None,
        },
    }


def decode_shannon(encoded: str, table: dict[str, str], block_size: int | None = None) -> str:
    if block_size is not None and block_size >= 2:
        return decode_shannon_block(encoded, table, block_size)
    return _decode_shannon_symbol(encoded, table)


def decode_shannon_block(encoded: str, table: dict[str, str], block_size: int) -> str:
    """Декодирование блочного кода Шеннона–Фано."""
    if block_size < 2:
        raise ValueError("Размер блока для блочного декодирования должен быть не менее 2")

    for symbol in table:
        if len(symbol) != block_size:
            raise ValueError(
                f"Таблица кодов не соответствует размеру блока k={block_size}"
            )

    decoded = _decode_shannon_symbol(encoded, table)
    return decoded.rstrip(" ")


def _decode_shannon_symbol(encoded: str, table: dict[str, str]) -> str:
    if not isinstance(encoded, str) or not encoded:
        raise ValueError("Закодированная строка не может быть пустой")
    if not all(bit in "01" for bit in encoded):
        raise ValueError("Закодированная строка может содержать только 0 и 1")
    if not table:
        raise ValueError("Таблица кодов не может быть пустой")

    reverse = {code: symbol for symbol, code in table.items()}
    if len(reverse) != len(table):
        raise ValueError("Таблица кодов содержит дублирующиеся коды")

    result: list[str] = []
    buffer = ""
    for bit in encoded:
        buffer += bit
        if buffer in reverse:
            result.append(reverse[buffer])
            buffer = ""

    if buffer:
        raise ValueError("Некорректная закодированная последовательность: неполный код в конце")

    return "".join(result)


def encode(text: str) -> tuple[str, dict]:
    data = encode_shannon(text)
    return data["encoded"], data["table"]


def decode(bits: str, codes: dict) -> str:
    return decode_shannon(bits, codes)

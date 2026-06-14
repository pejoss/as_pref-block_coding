"""Формирование статистического отчёта по префиксному кодированию."""

from __future__ import annotations

import math

from algorithms.common import char_frequencies, symbol_display_name


def _entropy(probabilities: list[float]) -> float:
    return -sum(p * math.log2(p) for p in probabilities if p > 0)


def _label_value(label: str, value: str | int) -> str:
    """Строка вида «Символ:значение» без пробела перед двоеточием."""
    return f"{label}:{value}"


from algorithms.common import block_frequencies, char_frequencies, symbol_display_name


def block_display_name(block: str) -> str:
    visible = block.replace(" ", "·")
    return f"«{visible}»"


def build_encoding_report(
    method_name: str,
    text: str,
    table: dict[str, str],
    encoded: str,
    block_size: int | None = None,
) -> str:
    total_chars = len(text)
    space_count = text.count(" ")
    letter_count = total_chars - space_count

    if block_size is not None and block_size >= 2:
        freq_items = block_frequencies(text, block_size)
        label_name = block_display_name
        unit_label = "блок"
        list_title = f"Блоки (k={block_size}), отсортированные по частоте:"
    else:
        freq_items = char_frequencies(text)
        label_name = symbol_display_name
        unit_label = "символ"
        list_title = "Буквы (и пробел), отсортированные по частоте и алфавиту:"

    total = sum(freq for _, freq in freq_items)

    probabilities: list[tuple[str, float, int, str]] = []
    for symbol, count in freq_items:
        prob = count / total if total else 0.0
        probabilities.append((symbol, prob, count, table[symbol]))

    lines: list[str] = [
        f"ОТЧЁТ ПО КОДИРОВАНИЮ ТЕКСТА МЕТОДОМ {method_name}",
        "",
        f"Общее количество символов (включая пробелы): {total_chars}",
        f"Количество пробелов: {space_count}",
        f"Количество букв: {letter_count}",
        "",
        list_title,
    ]

    for symbol, _, count, _ in probabilities:
        lines.append(_label_value(label_name(symbol), f" {count}"))

    lines.extend([
        "",
        f"Описание раздела: Для каждого {unit_label}a вычисляется:",
        "* количество появлений в тексте;",
        "* частота использования.",
        "",
        f"{'Блоки' if block_size and block_size >= 2 else 'Символы'} сортируются:",
        "1. по убыванию частоты;",
        "2. при одинаковой частоте — по алфавиту.",
        "",
        "Коды",
    ])

    for symbol, _, _, code in probabilities:
        lines.append(_label_value(label_name(symbol), f" {code}"))

    q_cp = sum(prob * len(code) for _, prob, _, code in probabilities)
    probs_only = [prob for _, prob, _, _ in probabilities]
    entropy = _entropy(probs_only)
    n_symbols = len(table)

    if n_symbols > 1:
        r_alphabet = (math.log2(n_symbols) - entropy) / math.log2(n_symbols)
    else:
        r_alphabet = 0.0

    redundancy = (q_cp - entropy) / q_cp if q_cp > 0 else 0.0
    efficiency = entropy / q_cp if q_cp > 0 else 0.0
    kraft_sum = sum(2 ** (-len(code)) for code in table.values())
    kraft_ok = kraft_sum <= 1.0 + 1e-9

    original_bits = total_chars * 8
    encoded_bits = len(encoded)
    real_ratio = encoded_bits / original_bits if original_bits else 0.0
    theoretical_ratio = entropy / 8.0
    comparison = real_ratio / theoretical_ratio if theoretical_ratio else 0.0

    lines.extend([
        "",
        "Средняя длина кодового слова",
        f"q_cp = {q_cp:.6f} бит/символ",
        "",
        "Энтропия источника",
        f"H = {entropy:.6f} бит/символ",
        "",
        "Избыточность алфавита",
        f"r_алф = {r_alphabet:.6f}",
        "",
        "Избыточность кода",
        f"r = {redundancy:.6f}",
        "",
        "Эффективность кода",
        f"K_эфф = {efficiency:.6f}",
        "",
        "Проверка неравенства Крафта",
        f"Σ 2^(-n_k) = {kraft_sum:.6f}",
        f"Условие Σ 2^(-n_k) ≤ 1: {'выполняется' if kraft_ok else 'не выполняется'}",
        "Описание: Проверка корректности префиксного кода.",
        "",
        f"Длина исходного сообщения в битах (ASCII: 8 бит на символ): {original_bits}",
        f"Длина закодированного сообщения в битах: {encoded_bits}",
        f"Реальный коэффициент сжатия: {real_ratio:.6f}",
        f"Теоретический коэффициент сжатия (H/8): {theoretical_ratio:.6f}",
        f"Сравнение: реальный/теоретический = {comparison:.6f}",
    ])

    return "\n".join(lines)

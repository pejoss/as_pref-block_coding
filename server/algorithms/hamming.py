"""Блочное кодирование расширенным кодом Хэмминга (SECDED)."""

from __future__ import annotations

from algorithms.common import validate_binary_bits


def _parity_bit_count(data_len: int) -> int:
    r = 0
    while (2**r) < data_len + r + 1:
        r += 1
    return r


def _is_parity_position(position: int) -> bool:
    return position > 0 and (position & (position - 1)) == 0


def _calc_r_from_hamming_length(n: int) -> int:
    r = 0
    while (2**r) - 1 < n:
        r += 1
    if (2**r) - 1 != n:
        raise ValueError("Длина закодированного слова не соответствует коду Хэмминга")
    return r


def _validate_extended_length(n_total: int) -> int:
    if n_total < 4 or (n_total & (n_total - 1)) != 0:
        raise ValueError(
            "Длина закодированного слова должна быть степенью двойки "
            "(кодовое слово Хэмминга + общий бит чётности)"
        )
    return n_total.bit_length() - 1


def _compute_syndrome(hamming_part: str) -> int:
    n = len(hamming_part)
    r = _calc_r_from_hamming_length(n)
    syndrome = 0
    for p in range(r):
        parity_pos = 2**p
        parity = 0
        for pos in range(1, n + 1):
            if pos & parity_pos:
                parity ^= int(hamming_part[pos - 1])
        if parity:
            syndrome += parity_pos
    return syndrome


def _overall_parity_ok(encoded: str) -> bool:
    parity = 0
    for ch in encoded:
        parity ^= int(ch)
    return parity == 0


def encode_hamming(bits: str) -> str:
    bits = validate_binary_bits(bits)
    r = _parity_bit_count(len(bits))
    n = 2**r - 1

    codeword = ["0"] * n
    data_index = 0
    for pos in range(1, n + 1):
        if _is_parity_position(pos):
            continue
        if data_index < len(bits):
            codeword[pos - 1] = bits[data_index]
            data_index += 1
        else:
            codeword[pos - 1] = "0"

    for p in range(r):
        parity_pos = 2**p
        parity = 0
        for pos in range(1, n + 1):
            if pos & parity_pos:
                parity ^= int(codeword[pos - 1])
        codeword[parity_pos - 1] = str(parity)

    hamming_part = "".join(codeword)
    overall = 0
    for ch in hamming_part:
        overall ^= int(ch)
    return hamming_part + str(overall)


def decode_hamming(encoded: str, data_len: int | None = None) -> dict:
    """
    Декодирование SECDED.
    error_count: 0 — без ошибок, 1 — одна ошибка исправлена, 2 — две ошибки.
    """
    encoded = validate_binary_bits(encoded)
    _validate_extended_length(len(encoded))

    hamming_part = encoded[:-1]
    syndrome = _compute_syndrome(hamming_part)
    overall_bad = not _overall_parity_ok(encoded)

    if syndrome == 0 and not overall_bad:
        return {
            "corrected": encoded,
            "data_bits": extract_data_bits(hamming_part, data_len),
            "had_error": False,
            "error_corrected": False,
            "error_count": 0,
            "error_position": None,
        }

    if syndrome != 0 and overall_bad:
        corrected_list = list(hamming_part)
        idx = syndrome - 1
        corrected_list[idx] = "1" if corrected_list[idx] == "0" else "0"
        corrected_hamming = "".join(corrected_list)
        overall = 0
        for ch in corrected_hamming:
            overall ^= int(ch)
        corrected = corrected_hamming + str(overall)
        return {
            "corrected": corrected,
            "data_bits": extract_data_bits(corrected_hamming, data_len),
            "had_error": True,
            "error_corrected": True,
            "error_count": 1,
            "error_position": syndrome,
        }

    if syndrome == 0 and overall_bad:
        corrected = hamming_part + ("1" if encoded[-1] == "0" else "0")
        return {
            "corrected": corrected,
            "data_bits": extract_data_bits(hamming_part, data_len),
            "had_error": True,
            "error_corrected": True,
            "error_count": 1,
            "error_position": len(encoded),
        }

    return {
        "corrected": encoded,
        "data_bits": "",
        "had_error": True,
        "error_corrected": False,
        "error_count": 2,
        "error_position": None,
    }


def extract_data_bits(codeword: str, data_len: int | None = None) -> str:
    """Извлечь информационные биты из кодового слова Хэмминга (без общего бита чётности)."""
    validate_binary_bits(codeword)
    n = len(codeword)
    _calc_r_from_hamming_length(n)

    data: list[str] = []
    for pos in range(1, n + 1):
        if not _is_parity_position(pos):
            data.append(codeword[pos - 1])
    result = "".join(data)
    if data_len is not None:
        return result[:data_len]
    return result


def encode_block(data_bits: str) -> str:
    return encode_hamming(data_bits)


def decode_block(encoded_bits: str) -> dict:
    return decode_hamming(encoded_bits)

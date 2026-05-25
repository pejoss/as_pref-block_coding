"""Блочное кодирование кодом Хэмминга."""


def encode_block(data_bits: str) -> str:
    """Закодировать блок данных."""
    raise NotImplementedError


def decode_block(encoded_bits: str) -> str:
    """Декодировать блок с проверкой/исправлением ошибок."""
    raise NotImplementedError

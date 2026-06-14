"""Unit-тесты алгоритмов кодирования (unittest; совместимо с pytest)."""

import unittest

from algorithms.common import TEXT_MAX_LEN, TEXT_MIN_LEN, normalize_encoding_text
from algorithms.hamming import decode_hamming, encode_hamming, extract_data_bits
from algorithms.huffman import build_huffman_tree, decode_huffman, encode_huffman
from algorithms.shannon_fano import (
    build_shannon_fano_table,
    decode_shannon,
    decode_shannon_block,
    encode_shannon,
)


class NormalizationTests(unittest.TestCase):
    def test_ignores_punctuation_and_latin(self):
        self.assertEqual(normalize_encoding_text("Привет, world!"), "Привет")

    def test_keeps_spaces(self):
        self.assertEqual(normalize_encoding_text("а б"), "а б")

    def test_empty_after_strip(self):
        with self.assertRaisesRegex(ValueError, "не содержит русских"):
            normalize_encoding_text("Hello123!!!")


class HuffmanTests(unittest.TestCase):
    def test_invalid_text(self):
        cases = [
            ("", "не содержит русских"),
            ("а", "должна быть от"),
            ("Hello", "не содержит русских"),
            ("  ", "не содержит русских"),
        ]
        for text, msg in cases:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, msg):
                    encode_huffman(text)

    def test_ignores_non_russian(self):
        result = encode_huffman("аб.в1")
        self.assertEqual(decode_huffman(result["encoded"], result["table"]), "абв")

    def test_text_too_long(self):
        with self.assertRaisesRegex(ValueError, "после обработки"):
            encode_huffman("а" * (TEXT_MAX_LEN + 1))

    def test_build_tree(self):
        table = build_huffman_tree("абба")
        self.assertEqual(set(table.keys()), {"а", "б"})

    def test_roundtrip(self):
        text = "ПриветМир"
        result = encode_huffman(text)
        self.assertEqual(result["stats"]["original_bits"], len(text) * 8)
        self.assertIn("ОТЧЁТ ПО КОДИРОВАНИЮ ТЕКСТА МЕТОДОМ ХАФФМАНА", result["report"])
        self.assertEqual(decode_huffman(result["encoded"], result["table"]), text)

    def test_single_symbol(self):
        text = "аааа"
        result = encode_huffman(text)
        self.assertEqual(result["table"]["а"], "0")
        self.assertEqual(decode_huffman(result["encoded"], result["table"]), text)

    def test_min_length(self):
        text = "а" * TEXT_MIN_LEN
        result = encode_huffman(text)
        self.assertEqual(decode_huffman(result["encoded"], result["table"]), text)

    def test_decode_invalid(self):
        with self.assertRaisesRegex(ValueError, "неполный код"):
            decode_huffman("01", {"а": "0", "б": "11"})


class ShannonFanoTests(unittest.TestCase):
    def test_table(self):
        table = build_shannon_fano_table("тест")
        self.assertEqual(set(table.keys()), set("тест"))

    def test_roundtrip(self):
        text = "ШеннонФано"
        result = encode_shannon(text)
        self.assertIn("ОТЧЁТ ПО КОДИРОВАНИЮ ТЕКСТА МЕТОДОМ ШЕННОНА–ФАНО", result["report"])
        self.assertEqual(decode_shannon(result["encoded"], result["table"]), text)

    def test_ignores_non_russian(self):
        result = encode_shannon("тест!!!")
        self.assertEqual(decode_shannon(result["encoded"], result["table"]), "тест")

    def test_block_roundtrip(self):
        text = "абрабра"
        block_size = 2
        result = encode_shannon(text, block_size=block_size)
        self.assertIn("блочное", result["report"])
        self.assertEqual(result["stats"]["block_size"], block_size)
        self.assertEqual(
            decode_shannon_block(result["encoded"], result["table"], block_size),
            text,
        )
        self.assertEqual(
            decode_shannon(result["encoded"], result["table"], block_size=block_size),
            text,
        )

    def test_block_decode_with_padding(self):
        text = "абраб"
        block_size = 2
        result = encode_shannon(text, block_size=block_size)
        self.assertEqual(decode_shannon_block(result["encoded"], result["table"], block_size), text)

    def test_block_decode_invalid_table(self):
        result = encode_shannon("абвг", block_size=2)
        with self.assertRaisesRegex(ValueError, "не соответствует"):
            decode_shannon_block(result["encoded"], result["table"], block_size=3)

    def test_block_size_too_large(self):
        with self.assertRaisesRegex(ValueError, "не может превышать"):
            encode_shannon("абв", block_size=5)


class HammingTests(unittest.TestCase):
    def test_roundtrip_no_error(self):
        data = "1011001"
        encoded = encode_hamming(data)
        result = decode_hamming(encoded, data_len=len(data))
        self.assertFalse(result["had_error"])
        self.assertEqual(result["error_count"], 0)
        self.assertIsNone(result["error_position"])
        self.assertEqual(result["data_bits"], data)

    def test_single_bit(self):
        encoded = encode_hamming("1")
        self.assertEqual(len(encoded), 4)
        result = decode_hamming(encoded, data_len=1)
        self.assertEqual(result["data_bits"], "1")

    def test_corrects_error(self):
        data = "1011001"
        encoded = encode_hamming(data)
        corrupted = list(encoded)
        flip_index = 5
        corrupted[flip_index] = "1" if corrupted[flip_index] == "0" else "0"
        result = decode_hamming("".join(corrupted), data_len=len(data))
        self.assertTrue(result["had_error"])
        self.assertTrue(result["error_corrected"])
        self.assertEqual(result["error_count"], 1)
        self.assertEqual(result["error_position"], flip_index + 1)
        self.assertEqual(result["data_bits"], data)

    def test_detects_double_error(self):
        data = "1011001"
        encoded = encode_hamming(data)
        corrupted = list(encoded)
        for flip_index in (2, 6):
            corrupted[flip_index] = "1" if corrupted[flip_index] == "0" else "0"
        result = decode_hamming("".join(corrupted), data_len=len(data))
        self.assertTrue(result["had_error"])
        self.assertFalse(result["error_corrected"])
        self.assertEqual(result["error_count"], 2)
        self.assertEqual(result["data_bits"], "")

    def test_invalid_bits(self):
        with self.assertRaisesRegex(ValueError, "только символы 0 и 1"):
            encode_hamming("102")
        with self.assertRaisesRegex(ValueError, "пустой"):
            encode_hamming("")

    def test_invalid_codeword_length(self):
        with self.assertRaisesRegex(ValueError, "степенью двойки"):
            decode_hamming("10110")


if __name__ == "__main__":
    unittest.main()

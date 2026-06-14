"""Префиксное кодирование методом Хаффмана."""

from __future__ import annotations

from collections import Counter

from algorithms.common import normalize_encoding_text
from algorithms.statistics import build_encoding_report


class HuffmanNode:
    def __init__(self, char=None, freq=0, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right

    def __lt__(self, other: HuffmanNode) -> bool:
        if self.freq == other.freq:
            if self.char is None:
                return False
            if other.char is None:
                return True
            return self.char < other.char
        return self.freq < other.freq


def heapify_min(arr: list[HuffmanNode], n: int, i: int) -> None:
    smallest = i
    left = 2 * i + 1
    right = 2 * i + 2

    if left < n and arr[left] < arr[smallest]:
        smallest = left
    if right < n and arr[right] < arr[smallest]:
        smallest = right

    if smallest != i:
        arr[i], arr[smallest] = arr[smallest], arr[i]
        heapify_min(arr, n, smallest)


def build_min_heap(arr: list[HuffmanNode]) -> None:
    n = len(arr)
    for i in range(n // 2 - 1, -1, -1):
        heapify_min(arr, n, i)


def extract_min(heap: list[HuffmanNode]) -> HuffmanNode | None:
    if not heap:
        return None

    min_node = heap[0]
    heap[0] = heap[-1]
    heap.pop()

    if heap:
        heapify_min(heap, len(heap), 0)

    return min_node


def insert_heap(heap: list[HuffmanNode], node: HuffmanNode) -> None:
    heap.append(node)
    i = len(heap) - 1

    while i > 0:
        parent = (i - 1) // 2
        if heap[parent] < heap[i]:
            break
        heap[i], heap[parent] = heap[parent], heap[i]
        i = parent


def _build_tree_from_frequencies(symbols_list: list[tuple[str, int]]) -> HuffmanNode:
    nodes = [HuffmanNode(char, freq) for char, freq in symbols_list]
    build_min_heap(nodes)

    while len(nodes) > 1:
        left = extract_min(nodes)
        right = extract_min(nodes)
        internal = HuffmanNode(None, left.freq + right.freq, left, right)
        insert_heap(nodes, internal)

    return nodes[0]


def _build_codes(node: HuffmanNode, code: str = "", codes_dict: dict[str, str] | None = None) -> dict[str, str]:
    if codes_dict is None:
        codes_dict = {}

    if node.char is not None:
        codes_dict[node.char] = code if code else "0"
        return codes_dict

    if node.left is not None:
        _build_codes(node.left, code + "0", codes_dict)
    if node.right is not None:
        _build_codes(node.right, code + "1", codes_dict)

    return codes_dict


def build_huffman_tree(text: str) -> dict[str, str]:
    """
    Построить дерево Хаффмана и вернуть таблицу кодов {символ: битовая строка}.
    """
    text = normalize_encoding_text(text)
    symbols_list = list(Counter(text).items())
    root = _build_tree_from_frequencies(symbols_list)
    return _build_codes(root)


def encode_huffman(text: str) -> dict:
    text = normalize_encoding_text(text)
    table = build_huffman_tree(text)
    encoded = "".join(table[ch] for ch in text)

    original_bits = len(text) * 8
    encoded_bits = len(encoded)
    compression_ratio = encoded_bits / original_bits if original_bits else 0.0
    report = build_encoding_report("ХАФФМАНА", text, table, encoded)

    return {
        "encoded": encoded,
        "table": table,
        "report": report,
        "stats": {
            "original_bits": original_bits,
            "encoded_bits": encoded_bits,
            "compression_ratio": round(compression_ratio, 6),
        },
    }


def decode_huffman(encoded: str, table: dict[str, str]) -> str:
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


# Совместимость со старым интерфейсом
def encode(text: str) -> tuple[str, dict]:
    data = encode_huffman(text)
    return data["encoded"], data["table"]


def decode(bits: str, codes: dict) -> str:
    return decode_huffman(bits, codes)

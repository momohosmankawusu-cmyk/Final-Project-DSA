"""Problem 3: Huffman Coding Implementation.

Solves Huffman coding for symbols a, b, c, d, e with frequencies 2, 4, 8, 16, 16,
logs each priority-queue merge step, computes optimal prefix codes, calculates
encoded file length, and verifies lossless encode/decode round-trip.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass

ASSIGNMENT_FREQUENCIES: dict[str, int] = {
    "a": 2,
    "b": 4,
    "c": 8,
    "d": 16,
    "e": 16,
}


@dataclass
class HuffmanNode:
    """Node in a Huffman binary tree."""

    freq: int
    symbol: str | None = None
    left: HuffmanNode | None = None
    right: HuffmanNode | None = None
    label: str = ""

    def is_leaf(self) -> bool:
        """Return True if this node represents an input symbol."""
        return self.symbol is not None


@dataclass(frozen=True)
class MergeStep:
    """Records one greedy merge operation during Huffman tree construction."""

    step: int
    left_label: str
    left_freq: int
    right_label: str
    right_freq: int
    merged_label: str
    merged_freq: int
    queue_after: list[tuple[str, int]]


def build_huffman_tree(
    frequencies: dict[str, int],
) -> tuple[HuffmanNode, list[MergeStep]]:
    """Build a Huffman tree using a min-heap priority queue.

    Tie-breaking uses an increasing insertion counter after pushing initial leaves
    sorted by symbol name, ensuring deterministic tree construction.
    """
    if not frequencies:
        raise ValueError("Frequencies dictionary must not be empty.")
    for sym, freq in frequencies.items():
        if freq <= 0:
            raise ValueError(f"Frequency for {sym!r} must be positive, got {freq}.")

    heap: list[tuple[int, int, HuffmanNode]] = []
    counter = 0
    for sym in sorted(frequencies):
        node = HuffmanNode(freq=frequencies[sym], symbol=sym, label=sym)
        heapq.heappush(heap, (node.freq, counter, node))
        counter += 1

    steps: list[MergeStep] = []
    step_num = 1
    while len(heap) > 1:
        _, _, left = heapq.heappop(heap)
        _, _, right = heapq.heappop(heap)
        merged_label = f"({left.label}+{right.label})"
        merged = HuffmanNode(
            freq=left.freq + right.freq,
            symbol=None,
            left=left,
            right=right,
            label=merged_label,
        )
        heapq.heappush(heap, (merged.freq, counter, merged))
        counter += 1

        snapshot = sorted(
            [(entry[2].label, entry[0]) for entry in heap],
            key=lambda item: (item[1], item[0]),
        )
        steps.append(
            MergeStep(
                step=step_num,
                left_label=left.label,
                left_freq=left.freq,
                right_label=right.label,
                right_freq=right.freq,
                merged_label=merged_label,
                merged_freq=merged.freq,
                queue_after=snapshot,
            )
        )
        step_num += 1

    root = heap[0][2]
    return root, steps


def generate_codes(root: HuffmanNode) -> dict[str, str]:
    """Traverse the Huffman tree to assign binary prefix codes (left='0', right='1')."""
    codes: dict[str, str] = {}

    def _walk(node: HuffmanNode, prefix: str) -> None:
        if node.is_leaf():
            assert node.symbol is not None
            codes[node.symbol] = prefix or "0"
            return
        if node.left is not None:
            _walk(node.left, prefix + "0")
        if node.right is not None:
            _walk(node.right, prefix + "1")

    _walk(root, "")
    return dict(sorted(codes.items()))


def calculate_encoded_length(frequencies: dict[str, int], codes: dict[str, str]) -> int:
    """Return total encoded bit length: sum(freq[s] * len(code[s]))."""
    return sum(frequencies[sym] * len(codes[sym]) for sym in frequencies)


def encode_text(text: str, codes: dict[str, str]) -> str:
    """Encode a string into a bitstring using the given Huffman code table."""
    return "".join(codes[ch] for ch in text)


def decode_bits(bitstring: str, root: HuffmanNode) -> str:
    """Decode a Huffman-encoded bitstring back into the original string."""
    if not bitstring:
        return ""
    if root.is_leaf():
        assert root.symbol is not None
        return root.symbol * len(bitstring)

    decoded: list[str] = []
    current = root
    for bit in bitstring:
        current = current.left if bit == "0" else current.right  # type: ignore[assignment]
        if current is None:
            raise ValueError("Invalid bitstring for this Huffman tree.")
        if current.is_leaf():
            assert current.symbol is not None
            decoded.append(current.symbol)
            current = root
    if current is not root:
        raise ValueError("Incomplete trailing bits in Huffman bitstring.")
    return "".join(decoded)


def format_huffman_report(frequencies: dict[str, int] | None = None) -> str:
    """Build the complete step-by-step Huffman coding output report."""
    freqs = frequencies or ASSIGNMENT_FREQUENCIES
    root, steps = build_huffman_tree(freqs)
    codes = generate_codes(root)
    encoded_bits = calculate_encoded_length(freqs, codes)
    total_symbols = sum(freqs.values())
    fixed_width = max(1, math.ceil(math.log2(len(freqs)))) if len(freqs) > 1 else 1
    fixed_bits = total_symbols * fixed_width
    savings_pct = ((fixed_bits - encoded_bits) / fixed_bits) * 100 if fixed_bits else 0.0
    avg_len = encoded_bits / total_symbols

    sample_text = "".join(sym * freq for sym, freq in sorted(freqs.items()))
    bitstream = encode_text(sample_text, codes)
    decoded_text = decode_bits(bitstream, root)

    lines = [
        "============================================================",
        "PROBLEM 3: HUFFMAN CODING",
        "============================================================",
        f"Input Frequencies: {freqs} (Total symbols = {total_symbols})",
        "",
        "Step-by-Step Priority Queue Merges:",
    ]
    for st in steps:
        queue_desc = ", ".join(f"{lbl}:{fr}" for lbl, fr in st.queue_after)
        lines.append(
            f"  Step {st.step}: Pop ({st.left_label}:{st.left_freq}) & "
            f"({st.right_label}:{st.right_freq}) -> Merge {st.merged_label}:{st.merged_freq} "
            f"| Queue: [{queue_desc}]"
        )

    lines.extend(["", "Generated Huffman Codes & Bit Contributions:"])
    lines.append("  Symbol | Freq | Code | Code Length | Total Bits")
    lines.append("  -------+------+------+-------------+-----------")
    for sym in sorted(freqs):
        code = codes[sym]
        freq = freqs[sym]
        contrib = freq * len(code)
        lines.append(f"    {sym}    | {freq:>4} | {code:<4} | {len(code):>11} | {contrib:>10}")

    lines.extend(
        [
            "",
            f"Total Encoded File Length : {encoded_bits} bits",
            f"Fixed-Length Baseline     : {fixed_bits} bits ({fixed_width} bits/symbol)",
            f"Compression Savings       : {savings_pct:.2f}% ({fixed_bits - encoded_bits} bits saved)",
            f"Average Codeword Length   : {avg_len:.4f} bits/symbol",
            f"Round-Trip Verification   : len(encoded)={len(bitstream)} bits, "
            f"decoded == original -> {decoded_text == sample_text}",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    """CLI entry point for Huffman Coding."""
    print(format_huffman_report(ASSIGNMENT_FREQUENCIES))


if __name__ == "__main__":
    main()

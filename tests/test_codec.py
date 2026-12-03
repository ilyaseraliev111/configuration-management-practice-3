"""Независимые эталоны машинного представления из спецификации."""

import unittest
from pathlib import Path

from src.assembler import parse_program
from src.codec import encode_program

ROOT = Path(__file__).resolve().parents[1]


class CodecTests(unittest.TestCase):
    """Проверки расположения полей и порядка байтов."""

    def test_control_bytes(self) -> None:
        """Все четыре последовательности совпадают с заданием."""
        text = (ROOT / "examples/opcodes.asm").read_text(encoding="utf-8")
        expected = bytes.fromhex(
            "77 01 00 00 0B 00 00 00 4F 03 00 00 01 00 00 00"
        )
        self.assertEqual(encode_program(parse_program(text)), expected)

    def test_high_operand_bits(self) -> None:
        """Операнды используют все разрешённые биты, оставляя резерв нулём."""
        program = parse_program("LOAD 0xffff\nSTORE 0xffffff")
        expected = bytes.fromhex("F7 FF 0F 00 FF FF FF 0F")
        self.assertEqual(encode_program(program), expected)

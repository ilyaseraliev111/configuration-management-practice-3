"""Проверки синтаксиса и полей промежуточного представления."""

import unittest
from pathlib import Path

from src.assembler import parse_program
from src.isa import Operation

ROOT = Path(__file__).resolve().parents[1]


class AssemblerTests(unittest.TestCase):
    """Примеры из задания и ошибки исходного текста."""

    def test_control_operands(self) -> None:
        """Все четыре команды дают A и B из спецификации."""
        source = (ROOT / "examples/opcodes.asm").read_text(encoding="utf-8")
        program = parse_program(source)
        fields = [(i.operation.value, i.operand) for i in program]
        self.assertEqual(fields, [(7, 23), (11, None), (15, 52), (1, None)])

    def test_spacing_comments_and_hex(self) -> None:
        """Регистр, комментарии, пустые строки и hex не искажают поля."""
        program = parse_program("\n  load\t0X17 ; comment\n\tstore 0052\r\n")
        self.assertEqual(program[0].operation, Operation.LOAD)
        self.assertEqual([i.operand for i in program], [23, 52])

    def test_field_limits(self) -> None:
        """Граничные значения 16-битной константы и 24-битного адреса."""
        program = parse_program("LOAD 0xffff\nSTORE 0xffffff")
        self.assertEqual([i.operand for i in program], [65535, 16777215])

    def test_rejects_bad_source(self) -> None:
        """Повреждённые или неизвестные команды не принимаются."""
        bad_lines = (
            "ADD 1", "LOAD", "LOAD -1", "LOAD 65536", "LOAD 1, 2",
            "NOT 1", "READ 2", "STORE 16777216", "STORE 0x", "LOAD 1_000",
        )
        for line in bad_lines:
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, "строка 2:"):
                    parse_program(f"; comment\n{line}")

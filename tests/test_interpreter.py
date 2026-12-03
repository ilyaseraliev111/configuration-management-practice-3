"""Проверки интерпретатора на реальных программах и плохом коде."""

import unittest
from pathlib import Path

from src.assembler import parse_program
from src.codec import encode_program
from src.interpreter import Machine

ROOT = Path(__file__).resolve().parents[1]


def execute(source: str) -> Machine:
    """Собрать и выполнить программу, затем вернуть состояние машины."""
    machine = Machine(encode_program(parse_program(source)))
    machine.run()
    return machine


class MachineTests(unittest.TestCase):
    """Проверки LOAD, READ, STORE и размещения кода и данных."""

    def test_copy_vector(self) -> None:
        """Данные скопированы без изменения исходных ячеек."""
        text = (ROOT / "examples/copy.asm").read_text(encoding="utf-8")
        machine = execute(text)
        expected = [17, 0, 255, 4096, 65535]
        source = machine.memory.snapshot(64, 68)
        copied = machine.memory.snapshot(80, 84)
        self.assertEqual(list(source.values()), expected)
        self.assertEqual(list(copied.values()), expected)

    def test_read_instruction_as_data(self) -> None:
        """READ может прочитать машинное слово из области кода."""
        machine = execute("LOAD 0\nREAD\nSTORE 64")
        self.assertEqual(machine.memory.read(64), 7)

    def test_fetch_uses_updated_memory(self) -> None:
        """STORE в область кода меняет следующую выбранную команду."""
        machine = execute("LOAD 0x27\nSTORE 2\nLOAD 99\nSTORE 64")
        self.assertEqual(machine.memory.read(2), 0x27)
        self.assertEqual(machine.memory.read(64), 2)

    def test_high_address_and_unwritten_cell(self) -> None:
        """Крайний адрес допустим, а незаписанное слово равно нулю."""
        source = "LOAD 65535\nREAD\nSTORE 0xfffffe\nLOAD 8\nSTORE 0xffffff"
        machine = execute(source)
        self.assertEqual(
            machine.memory.snapshot(0xfffffe, 0xffffff),
            {"16777214": 0, "16777215": 8},
        )

    def test_rejects_truncated_file(self) -> None:
        """Неполная команда отклоняется при загрузке."""
        with self.assertRaisesRegex(ValueError, "кратна 4"):
            Machine(bytes.fromhex("77 01 00"))

    def test_rejects_unknown_opcode(self) -> None:
        """Отчёт об ошибке содержит адрес команды и неизвестный код A."""
        with self.assertRaisesRegex(ValueError, "адресу 1: .*A=0"):
            Machine(bytes.fromhex("77010000 00000000")).run()

    def test_rejects_reserved_bits(self) -> None:
        """READ и LOAD не могут использовать зарезервированные биты."""
        for word in ("1B000000", "07001000"):
            with self.subTest(word=word):
                with self.assertRaisesRegex(ValueError, "резервные биты"):
                    Machine(bytes.fromhex(word)).run()

    def test_not_example(self) -> None:
        """Инверсия 23 и повторная инверсия сохраняются в памяти."""
        source = (ROOT / "examples/not.asm").read_text(encoding="utf-8")
        machine = execute(source)
        self.assertEqual(
            machine.memory.snapshot(64, 65), {"64": 0xFFFFFFE8, "65": 23}
        )

    def test_not_zero_sets_all_32_bits(self) -> None:
        """Инверсия нуля выставляет все 32 бита, а не только младшие 16."""
        machine = execute("LOAD 0\nNOT\nSTORE 64")
        self.assertEqual(machine.memory.read(64), 0xFFFFFFFF)

    def test_not_result_outside_address_space_raises_on_read(self) -> None:
        """Значение может быть словом данных, но не 24-битным адресом."""
        with self.assertRaisesRegex(ValueError, "адресу 2: .*4294967295"):
            execute("LOAD 0\nNOT\nREAD")

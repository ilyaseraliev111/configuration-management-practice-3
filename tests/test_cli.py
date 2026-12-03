"""Проверки интерфейса CLI и созданных файлов."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str | Path) -> subprocess.CompletedProcess[str]:
    """Запустить команду в отдельном процессе для проверки CLI."""
    command = [sys.executable, "-X", "utf8", "-m", "src.main"]
    return subprocess.run(
        [*command, *map(str, args)],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


class CliTests(unittest.TestCase):
    """Проверки выхода из процесса и содержимого результатов."""

    def test_assemble_writes_binary_and_prints_bytes(self) -> None:
        """Флаг --test показывает одну строку байтов на команду."""
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "output dir" / "test.bin"
            result = run_cli(
                "assemble", "examples/opcodes.asm", target, "--test"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            expected = bytes.fromhex("77010000 0B000000 4F030000 01000000")
            self.assertEqual(target.read_bytes(), expected)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "0x77, 0x01, 0x00, 0x00",
                "0x0B, 0x00, 0x00, 0x00",
                "0x4F, 0x03, 0x00, 0x00",
                "0x01, 0x00, 0x00, 0x00",
                "Ассемблировано команд: 4",
            ],
        )

    def test_assemble_reports_error_without_overwriting(self) -> None:
        """Ошибка разбора оставляет прежний результат нетронутым."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "wrong.asm"
            target = Path(folder) / "previous.bin"
            source.write_text("NOT 1\n", encoding="utf-8")
            target.write_bytes(b"previous")
            result = run_cli("assemble", source, target)
            self.assertEqual(result.returncode, 1)
            self.assertIn("строка 1", result.stderr)
            self.assertIn("NOT", result.stderr)
            self.assertEqual(target.read_bytes(), b"previous")


    def test_run_writes_selected_addresses(self) -> None:
        """CLI пишет JSON только для запрошенного диапазона."""
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "copy.bin"
            dump = Path(folder) / "output dir" / "copy.dump.json"
            assembled = run_cli("assemble", "examples/copy.asm", target)
            self.assertEqual(assembled.returncode, 0, assembled.stderr)
            result = run_cli("run", target, dump, "--range", "0x50", "84")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Выполнено команд: 25", result.stdout)
            self.assertEqual(
                json.loads(dump.read_text(encoding="utf-8")),
                {"80": 17, "81": 0, "82": 255, "83": 4096, "84": 65535},
            )

    def test_reversed_range_does_not_create_dump(self) -> None:
        """Диапазон с обратными границами завершается ошибкой."""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "one.bin"
            binary.write_bytes(bytes.fromhex("07000000"))
            dump = Path(folder) / "bad.dump.json"
            result = run_cli("run", binary, dump, "--range", "8", "7")
            self.assertEqual(result.returncode, 1)
            self.assertIn("начало диапазона больше конца", result.stderr)
            self.assertFalse(dump.exists())

    def test_not_cli_dumps_unsigned_result(self) -> None:
        """Выходной JSON хранит результат NOT и восстановленное число."""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "not.bin"
            dump = Path(folder) / "not.dump.json"
            assembled = run_cli("assemble", "examples/not.asm", binary)
            self.assertEqual(assembled.returncode, 0, assembled.stderr)
            result = run_cli("run", binary, dump, "--range", "64", "65")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                json.loads(dump.read_text(encoding="utf-8")),
                {"64": 4294967272, "65": 23},
            )

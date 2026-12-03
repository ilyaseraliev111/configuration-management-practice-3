"""Запуск примеров этапов 2–4 через публичный CLI."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = (sys.executable, "-X", "utf8", "-m", "src.main")
CONTROL_BYTES = bytes.fromhex("77 01 00 00 0B 00 00 00 4F 03 00 00 01 00 00 00")
COPY_VALUES = [17, 0, 255, 4096, 65535]


def run_cli(*args: str | Path) -> None:
    """Запустить CLI, записать его вывод и сообщить об ошибке."""
    result = subprocess.run(
        [*CLI, *map(str, args)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
    )
    print(result.stdout, end="")


def assemble(name: str, folder: Path, *, show_bytes: bool = False) -> Path:
    """Собрать демонстрационную программу во временный бинарный файл."""
    binary = folder / f"{name}.bin"
    options = ("--test",) if show_bytes else ()
    run_cli("assemble", ROOT / "examples" / f"{name}.asm", binary, *options)
    return binary


def execute(binary: Path, start: int, end: int) -> dict[str, int]:
    """Исполнить бинарник, загрузить JSON-дамп и показать его."""
    dump = binary.with_suffix(".dump.json")
    run_cli("run", binary, dump, "--range", str(start), str(end))
    data = json.loads(dump.read_text(encoding="utf-8"))
    print(json.dumps(data, indent=2))
    return data


def main() -> None:
    """Проверить эталонный машинный код, копирование и NOT."""
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        print("Этап 2: эталонные байты")
        binary = assemble("opcodes", work, show_bytes=True)
        if binary.read_bytes() != CONTROL_BYTES:
            raise RuntimeError("байты не совпадают со спецификацией")
        print("\nЭтап 3: копия массива в ячейках 80–84")
        copy_dump = execute(assemble("copy", work), 80, 84)
        if list(copy_dump.values()) != COPY_VALUES:
            raise RuntimeError("копия массива неверна")
        print("\nЭтап 4: NOT и двойная инверсия")
        not_dump = execute(assemble("not", work), 64, 65)
        if not_dump != {"64": 4294967272, "65": 23}:
            raise RuntimeError("результат NOT неверен")
    print("\nЭтапы 2–4: демонстрационные проверки пройдены.")


if __name__ == "__main__":
    main()

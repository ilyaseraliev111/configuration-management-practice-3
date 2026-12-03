"""Общий запуск демонстрационных программ через штатный CLI."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = (sys.executable, "-X", "utf8", "-m", "src.main")
SUCCESS = 0


def run_cli(*args: str | Path) -> str:
    """Запустить CLI с указанными аргументами и показать его вывод."""
    result = subprocess.run(
        [*CLI, *map(str, args)],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    if result.returncode != SUCCESS:
        raise SystemExit(result.returncode)
    return result.stdout


def assemble(
    name: str, folder: Path, *, test: bool = False
) -> tuple[Path, str]:
    """Передать исходный файл и путь результата ассемблеру."""
    source = ROOT / "examples" / f"{name}.asm"
    binary = folder / f"{name}.bin"
    options = ("--test",) if test else ()
    return binary, run_cli("assemble", source, binary, *options)


def execute(binary: Path, start: int, end: int) -> dict[str, int]:
    """Выполнить программу, показать и прочитать JSON-дамп."""
    dump = binary.with_suffix(".dump.json")
    run_cli("run", binary, dump, "--range", str(start), str(end))
    data = json.loads(dump.read_text(encoding="utf-8"))
    print(json.dumps(data, indent=2))
    return data

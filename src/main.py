"""Интерфейс командной строки ассемблера."""

import argparse
import sys
from pathlib import Path

from .assembler import format_fields, parse_program


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Прочитать команду, пути и режим тестирования."""
    parser = argparse.ArgumentParser(
        description="Учебная виртуальная машина: вариант 29.",
        allow_abbrev=False,
    )
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser(
        "assemble", help="разобрать программу", allow_abbrev=False
    )
    assembler.add_argument("source", type=Path, help="исходный файл UTF-8")
    assembler.add_argument("binary", type=Path, help="выходной бинарный файл")
    assembler.add_argument("--test", action="store_true", help="вывести A и B")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Запустить разбор и вернуть код завершения."""
    args = parse_args(argv)
    try:
        program = parse_program(args.source.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in program:
            print(format_fields(instruction))
    print(f"Ассемблировано команд: {len(program)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

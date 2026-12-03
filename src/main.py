"""Интерфейс командной строки ассемблера и интерпретатора."""

import argparse
import json
import sys
from pathlib import Path

from .assembler import parse_integer, parse_program
from .codec import encode_program, format_bytes
from .interpreter import Machine


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Прочитать команду, пути и параметры её выполнения."""
    parser = argparse.ArgumentParser(
        description="Учебная виртуальная машина: вариант 29.",
        allow_abbrev=False,
    )
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser(
        "assemble", help="собрать двоичную программу", allow_abbrev=False
    )
    assembler.add_argument("source", type=Path, help="исходный файл UTF-8")
    assembler.add_argument("binary", type=Path, help="выходной бинарный файл")
    assembler.add_argument(
        "--test", action="store_true", help="вывести байты каждой команды"
    )
    interpreter = commands.add_parser(
        "run", help="выполнить бинарную программу", allow_abbrev=False
    )
    interpreter.add_argument("binary", type=Path, help="входной бинарник")
    interpreter.add_argument("dump", type=Path, help="выходной JSON-дамп")
    interpreter.add_argument(
        "--range", nargs=2, metavar=("START", "END"), type=parse_integer,
        dest="dump_range", required=True, help="адреса дампа, включительно",
    )
    return parser.parse_args(argv)


def output_path(source: Path, target: Path) -> Path:
    """Подготовить каталог результата и не затирать входной файл."""
    if source.resolve() == target.resolve():
        raise ValueError("пути входного и выходного файлов должны отличаться")
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def assemble(args: argparse.Namespace) -> None:
    """Прочитать текст, записать машинный код и напечатать результат."""
    program = parse_program(args.source.read_text(encoding="utf-8-sig"))
    binary = encode_program(program)
    output_path(args.source, args.binary).write_bytes(binary)
    if args.test:
        for line in format_bytes(binary):
            print(line)
    print(f"Ассемблировано команд: {len(program)}")


def interpret(args: argparse.Namespace) -> None:
    """Выполнить бинарник и сохранить выбранные слова памяти в JSON."""
    machine = Machine(args.binary.read_bytes())
    machine.run()
    result = machine.memory.snapshot(*args.dump_range)
    target = output_path(args.binary, args.dump)
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Выполнено команд: {machine.instruction_count}")


def main(argv: list[str] | None = None) -> int:
    """Запустить выбранную команду и вернуть код завершения."""
    args = parse_args(argv)
    commands = {"assemble": assemble, "run": interpret}
    try:
        commands[args.command](args)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

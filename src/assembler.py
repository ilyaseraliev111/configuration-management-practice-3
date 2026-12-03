"""Разбор программы на мнемоники и числовые поля."""

import re

from .isa import Instruction, Operation

INTEGER = re.compile(r"(?:[0-9]+|0[xX][0-9a-fA-F]+)")
MAX_ARGUMENTS = 1


def parse_integer(token: str) -> int:
    """Прочитать десятичное число или число с префиксом 0x."""
    if INTEGER.fullmatch(token) is None:
        raise ValueError(f"ожидается неотрицательное целое число: {token!r}")
    base = 16 if token.lower().startswith("0x") else 10
    return int(token, base)


def parse_instruction(words: list[str]) -> Instruction:
    """Прочитать одну команду и проверить синтаксис аргумента."""
    mnemonic, *args = words
    try:
        operation = Operation[mnemonic.upper()]
    except KeyError:
        raise ValueError(f"неизвестная команда {mnemonic!r}") from None
    if len(args) > MAX_ARGUMENTS:
        raise ValueError(f"{operation.name}: не более одного аргумента")
    operand = parse_integer(args[0]) if args else None
    return Instruction(operation, operand)


def parse_program(source: str) -> list[Instruction]:
    """Преобразовать текст в команды; к ошибке добавить номер строки."""
    program = []
    for line_no, line in enumerate(source.splitlines(), start=1):
        words = line.partition(";")[0].split()
        if not words:
            continue
        try:
            program.append(parse_instruction(words))
        except ValueError as exc:
            raise ValueError(f"строка {line_no}: {exc}") from exc
    return program


def format_fields(instruction: Instruction) -> str:
    """Представить поля A и B в формате контрольного задания."""
    result = f"A={instruction.operation.value}"
    if instruction.operand is not None:
        result += f", B={instruction.operand}"
    return result

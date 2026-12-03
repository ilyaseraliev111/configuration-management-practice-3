"""Команды, размеры полей и тип промежуточного представления."""

from dataclasses import dataclass
from enum import IntEnum

WORD_BYTES = 4
BITS_PER_BYTE = 8
WORD_BITS = WORD_BYTES * BITS_PER_BYTE
OPCODE_BITS = 4
CONSTANT_BITS = 16
ADDRESS_BITS = 24
MIN_UNSIGNED = 0


class Operation(IntEnum):
    """Мнемоники и значения поля A."""

    LOAD = 7
    READ = 11
    STORE = 15
    NOT = 1


OPERAND_BITS = {Operation.LOAD: CONSTANT_BITS, Operation.STORE: ADDRESS_BITS}


def bit_mask(width: int) -> int:
    """Вернуть маску с заданным числом младших единичных битов."""
    return (1 << width) - 1


@dataclass(frozen=True)
class Instruction:
    """Разобранная команда с операцией A и необязательным полем B."""

    operation: Operation
    operand: int | None = None

    def __post_init__(self) -> None:
        """Проверить наличие аргумента и допустимую ширину поля B."""
        width = OPERAND_BITS.get(self.operation)
        name = self.operation.name
        if width is None:
            if self.operand is not None:
                raise ValueError(f"{name} не принимает аргументы")
            return
        limit = bit_mask(width)
        if self.operand is None:
            raise ValueError(f"{name} требует один аргумент")
        if not MIN_UNSIGNED <= self.operand <= limit:
            raise ValueError(f"аргумент {name} должен быть от 0 до {limit}")

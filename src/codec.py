"""Преобразование промежуточного представления в машинный код."""

from collections.abc import Iterable

from .isa import (
    OPCODE_BITS,
    OPERAND_BITS,
    WORD_BYTES,
    Instruction,
    Operation,
    bit_mask,
)

BYTE_ORDER = "little"


def encode_instruction(instruction: Instruction) -> bytes:
    """Разместить A в младших битах, B выше и вернуть четыре байта."""
    operand = instruction.operand if instruction.operand is not None else 0
    word = (operand << OPCODE_BITS) | instruction.operation.value
    return word.to_bytes(WORD_BYTES, BYTE_ORDER)


def encode_program(program: Iterable[Instruction]) -> bytes:
    """Объединить 4-байтовые команды без заголовка и разделителей."""
    return b"".join(encode_instruction(instruction) for instruction in program)


def format_bytes(binary: bytes) -> Iterable[str]:
    """Дать строку с hex-байтами для каждой команды."""
    for offset in range(0, len(binary), WORD_BYTES):
        word = binary[offset:offset + WORD_BYTES]
        yield ", ".join(f"0x{byte:02X}" for byte in word)


def decode_word(word: int) -> Instruction:
    """Выделить A и B из машинного слова и проверить резервные биты."""
    opcode = word & bit_mask(OPCODE_BITS)
    try:
        operation = Operation(opcode)
    except ValueError:
        raise ValueError(f"неизвестный код операции A={opcode}") from None
    width = OPERAND_BITS.get(operation, 0)
    operand = word >> OPCODE_BITS
    if operand > bit_mask(width):
        raise ValueError(f"ненулевые резервные биты команды {operation.name}")
    return Instruction(operation, operand if width else None)

"""Загрузка бинарника, выборка и выполнение команд УВМ."""

from .codec import BYTE_ORDER, decode_word
from .isa import WORD_BYTES, Instruction, Operation
from .memory import ADDRESS_COUNT, Memory


class Machine:
    """Машина с аккумулятором и общей памятью для кода и данных."""

    def __init__(self, binary: bytes) -> None:
        """Загрузить машинные слова подряд, начиная с адреса 0."""
        count, trailing = divmod(len(binary), WORD_BYTES)
        if trailing:
            raise ValueError(
                f"длина бинарника должна быть кратна {WORD_BYTES} байтам"
            )
        if count > ADDRESS_COUNT:
            raise ValueError("программа не помещается в память")
        self.instruction_count = count
        self.accumulator = 0
        self.memory = Memory()
        for address, offset in enumerate(range(0, len(binary), WORD_BYTES)):
            chunk = binary[offset:offset + WORD_BYTES]
            word = int.from_bytes(chunk, BYTE_ORDER)
            self.memory.write(address, word)

    def run(self) -> None:
        """Выбирать команды из общей памяти до исходного конца программы."""
        for address in range(self.instruction_count):
            try:
                instruction = decode_word(self.memory.read(address))
                self.execute(instruction)
            except ValueError as exc:
                raise ValueError(f"команда по адресу {address}: {exc}") from exc

    def execute(self, instruction: Instruction) -> None:
        """Выполнить базовую команду с памятью или константой."""
        match instruction.operation, instruction.operand:
            case Operation.LOAD, int(value):
                self.accumulator = value
            case Operation.READ, None:
                self.accumulator = self.memory.read(self.accumulator)
            case Operation.STORE, int(address):
                self.memory.write(address, self.accumulator)
            case _:
                name = instruction.operation.name
                raise ValueError(f"{name} ещё не реализована интерпретатором")

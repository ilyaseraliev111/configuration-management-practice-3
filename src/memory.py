"""Единая память команд и данных с адресацией 32-битных слов."""

from .isa import ADDRESS_BITS, MIN_UNSIGNED, WORD_BITS, bit_mask

ADDRESS_COUNT = 1 << ADDRESS_BITS
MAX_ADDRESS = ADDRESS_COUNT - 1
MAX_WORD = bit_mask(WORD_BITS)


def check_address(address: int) -> None:
    """Отклонить адреса за пределами 24-битного пространства."""
    if not MIN_UNSIGNED <= address <= MAX_ADDRESS:
        raise ValueError(f"адрес {address} должен быть от 0 до {MAX_ADDRESS}")


class Memory:
    """Разреженная память: значение незаписанного слова равно нулю."""

    def __init__(self) -> None:
        """Создать пустое хранилище слов."""
        self._words: dict[int, int] = {}

    def read(self, address: int) -> int:
        """Прочитать одно слово."""
        check_address(address)
        return self._words.get(address, 0)

    def write(self, address: int, value: int) -> None:
        """Записать одно беззнаковое 32-битное слово."""
        check_address(address)
        if not MIN_UNSIGNED <= value <= MAX_WORD:
            raise ValueError(f"число {value} не помещается в слово памяти")
        self._words[address] = value

    def snapshot(self, start: int, end: int) -> dict[str, int]:
        """Вернуть все ячейки диапазона, включая обе границы."""
        check_address(start)
        check_address(end)
        if start > end:
            raise ValueError("начало диапазона больше конца")
        return {
            str(address): self.read(address)
            for address in range(start, end + 1)
        }

"""Демонстрация копирования массива на ветке третьего этапа."""

import tempfile
from pathlib import Path

if __package__:
    from .demo_common import assemble, execute
else:
    from demo_common import assemble, execute

EXPECTED = {"80": 17, "81": 0, "82": 255, "83": 4096, "84": 65535}


def main() -> None:
    """Собрать программу копирования и сверить ячейки 80–84."""
    print("Этап 3: копирование массива из 64–68 в 80–84")
    with tempfile.TemporaryDirectory() as folder:
        binary, _ = assemble("copy", Path(folder))
        if execute(binary, 80, 84) != EXPECTED:
            raise SystemExit("В дампе нет ожидаемой копии массива.")
    print("Этап 3: все проверки пройдены")


if __name__ == "__main__":
    main()

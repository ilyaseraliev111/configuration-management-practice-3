"""Демонстрация полей A и B на ветке первого этапа."""

import tempfile
from pathlib import Path

if __package__:
    from .demo_common import assemble
else:
    from demo_common import assemble

EXPECTED = (
    "A=7, B=23",
    "A=11",
    "A=15, B=52",
    "A=1",
    "Ассемблировано команд: 4",
)


def main() -> None:
    """Проверить поля и убедиться, что бинарник ещё не создаётся."""
    print("Этап 1: поля команд")
    with tempfile.TemporaryDirectory() as folder:
        binary, output = assemble("opcodes", Path(folder), test=True)
        if tuple(output.splitlines()) != EXPECTED or binary.exists():
            raise SystemExit("Ожидались поля A и B. Проверь ветку stage1-ir.")
    print("Этап 1: все проверки пройдены")


if __name__ == "__main__":
    main()

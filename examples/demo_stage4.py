"""Демонстрация побитового NOT на ветке четвёртого этапа."""

import tempfile
from pathlib import Path

if __package__:
    from .demo_common import assemble, execute
else:
    from demo_common import assemble, execute

EXPECTED = {"64": 4294967272, "65": 23}


def main() -> None:
    """Сверить сохранённые результаты NOT и двойного NOT."""
    print("Этап 4: побитовое NOT и двойная инверсия")
    with tempfile.TemporaryDirectory() as folder:
        binary, _ = assemble("not", Path(folder))
        if execute(binary, 64, 65) != EXPECTED:
            raise SystemExit("Результат NOT в дампе не совпал с ожидаемым.")
    print("Этап 4: все проверки пройдены")


if __name__ == "__main__":
    main()

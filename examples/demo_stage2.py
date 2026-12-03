"""Демонстрация машинного кода на ветке второго этапа."""

import tempfile
from pathlib import Path

if __package__:
    from .demo_common import assemble
else:
    from demo_common import assemble

EXPECTED = bytes.fromhex("77 01 00 00 0B 00 00 00 4F 03 00 00 01 00 00 00")


def main() -> None:
    """Собрать четыре контрольные команды и сверить файл с эталоном."""
    print("Этап 2: эталонные байты")
    with tempfile.TemporaryDirectory() as folder:
        binary, _ = assemble("opcodes", Path(folder), test=True)
        if not binary.is_file() or binary.read_bytes() != EXPECTED:
            raise SystemExit("Проверь эталонные байты на ветке stage2-binary.")
    print("Этап 2: все проверки пройдены")


if __name__ == "__main__":
    main()

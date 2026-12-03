"""Запуск демонстраций этапов 2–4 на итоговой версии."""

if __package__:
    from . import demo_stage2, demo_stage3, demo_stage4
else:
    import demo_stage2
    import demo_stage3
    import demo_stage4


def main() -> None:
    """Выполнить три демонстрации на текущем снимке проекта."""
    for demo in (demo_stage2, demo_stage3, demo_stage4):
        demo.main()
        print()
    print("Этапы 2–4: демонстрационные проверки пройдены.")


if __name__ == "__main__":
    main()

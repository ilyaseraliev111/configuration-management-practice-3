# Показ этапов 1–4 на семинаре

Открой терминал в папке проекта. В Windows блоки ниже вводятся
в PowerShell; если команда `python` не находится, используй `py -3`.
Каждый этап отмечен отдельной веткой и коммитом.

## 1. Поля команд

```powershell
git log --reverse --oneline
git switch stage1-ir
python -m src.main assemble examples/opcodes.asm out/opcodes.bin --test
git switch main
```

Ожидается: `A=7, B=23`, `A=11`, `A=15, B=52`, `A=1`.
Ассемблер понимает мнемонику, проверяет аргумент и хранит A и B
в объекте. На первом этапе бинарный файл ещё не записывается.

## 2. Машинный код

```powershell
.\run.bat assemble examples/opcodes.asm out/opcodes.bin --test
```

Ожидается:

```text
0x77, 0x01, 0x00, 0x00
0x0B, 0x00, 0x00, 0x00
0x4F, 0x03, 0x00, 0x00
0x01, 0x00, 0x00, 0x00
Ассемблировано команд: 4
```

Как объяснить первую команду: у `LOAD 23` код операции 7.
Число 23 — это `0x17`. Сдвигаем `0x17` на четыре бита влево,
добавляем в младшие биты 7 и получаем слово `0x00000177`.
При записи младшим байтом вперёд это `77 01 00 00`.

## 3. Чтение и запись памяти

```powershell
.\run.bat assemble examples/copy.asm out/copy.bin
.\run.bat run out/copy.bin out/copy.json --range 80 84
Get-Content out/copy.json
```

В ячейках 80–84: 17, 0, 255, 4096, 65 535.
Чтобы показать сохранённый исходник, повтори запуск с диапазоном 64–68.
Для копирования первого слова программа делает `LOAD 64` (брать адрес 64),
`READ` (заменить адрес на хранящееся там число 17) и `STORE 80`
(записать число в ячейку 80). Код и данные — слова одной памяти.

## 4. Побитовое «не»

```powershell
.\run.bat assemble examples/not.asm out/not.bin
.\run.bat run out/not.bin out/not.json --range 64 65
Get-Content out/not.json
```

В ячейке 64 получится 4 294 967 272 (hex `FFFFFFE8`),
в 65 — 23. `NOT` меняет каждый из 32 битов: ноль на единицу,
единицу на ноль. Маска `0xFFFFFFFF` ограничивает результат шириной
слова; без неё Python показал бы отрицательное число `-24`.

Общая проверка: `python -m unittest discover -s tests -v`.
Один запуск примеров этапов 2–4: `python -m examples.demo`.

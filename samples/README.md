# Эталонные трассы

Пять записей `btmon -w` с двух виртуальных контроллеров стенда [lab/](../lab/README.md). Личных данных в них нет: адреса и ключи сгенерированы. Нужны, чтобы разбирать обмен из модулей 01–05 без железа и сверять свой парсер с `btmon`.

| Файл | Что внутри | Где пригодится |
|---|---|---|
| [init.snoop](init.snoop) | `hciconfig hci0 down`, затем `up`: инициализация контроллера ядром | 02, 08 |
| [le-gatt.snoop](le-gatt.snoop) | LE scan, соединение, поиск сервисов, чтение, notifications | 02 (project-05), 05 |
| [le-pair.snoop](le-pair.snoop) | LE Secure Connections, Numeric Comparison | 01 (project-02), 03 (project-07) |
| [le-coc.snoop](le-coc.snoop) | L2CAP LE CoC, PSM 0x0083, кредиты | 04 (project-09) |
| [bredr-pair.snoop](bredr-pair.snoop) | BR/EDR SSP, вывод LE-ключей через BR/EDR (CTKD), SDP | 01, 04 |

```bash
btmon -r samples/le-gatt.snoop -i hci0 | less    # только сторона central
python3 templates/btsnoop-parser.py samples/le-gatt.snoop
wireshark samples/le-gatt.snoop
```

Оба контроллера записаны в один файл: hci0 (00:AA:01:00:00:00) — central, hci1 (00:AA:01:01:00:01) — peripheral. Каждый пакет поэтому виден дважды: отправленный одной стороной и принятый другой. Фильтр по адаптеру убирает повтор.

## Чем они отличаются от записей с железа

- Задержек эфира почти нет: ответы приходят за микросекунды.
- Числовое значение в `bredr-pair` — 000000, а Link Key — `00 01 02 …`: эмулятор не считает криптографию BR/EDR. В `le-pair` её считает ядро, и числа настоящие.
- `btmon` подписывает адреса «Intel Corporation»: OUI 00:AA:01 зарегистрирован на Intel, к эмулятору это отношения не имеет.
- Вендорных команд при init нет.
- `bluetoothd` на обеих сторонах один, поэтому hci1 тоже ищет сервисы у hci0, и запросы ATT идут навстречу друг другу.

## Задания

Сначала найди сам, ответы ниже.

1. `init`: какую команду ядро отправляет первой и какая версия HCI у контроллера?
2. `le-gatt`: какой командой начинается scan и почему это не `LE_Set_Scan_Parameters` (0x200B)?
3. `le-gatt`: какой MTU согласован и каким запросом читается список сервисов?
4. `le-gatt`: какой handle у значения характеристики `…def1`, и что записывается, чтобы включить notify?
5. `le-pair`: по каким двум полям `Pairing Request` видно, что будет Numeric Comparison?
6. `le-pair`: какое число увидел бы пользователь?
7. `le-coc`: сколько K-frames занял SDU в 600 байт и сколько кредитов вернул получатель?
8. `bredr-pair`: почему `IO capability` здесь `DisplayYesNo`, хотя агент зарегистрирован как `KeyboardDisplay`?

## Ответы

1. `HCI_Reset` (0x0C03). `Read_Local_Version_Information` возвращает 0x09 — Bluetooth 5.0.
2. `LE_Set_Extended_Scan_Parameters` (0x2041) и `LE_Set_Extended_Scan_Enable` (0x2042). Контроллер поддерживает extended advertising, и ядро выбирает новые команды; смешивать их со старыми спека запрещает. Отчёты поэтому приходят как `LE_Extended_Advertising_Report` (subevent 0x0D).
3. 517: обе стороны отправили `Exchange MTU` с этим значением. Сервисы — `Read By Group Type Request` (0x10) с типом 0x2800, несколько раз, пока не придёт `Attribute Not Found`.
4. Значение — handle 0x0015 (объявление — 0x0014), CCC — 0x0016. В CCC записывается `01 00`.
5. `Authentication requirement` содержит SC и MITM у обеих сторон, а `IO capability` у обеих — `KeyboardDisplay`. Без MITM был бы Just Works, без SC — Passkey Entry.
6. 839896: `Value: 0x000cd0d8` в событии `User Confirmation Request` mgmt. Ядро вычисляет его из публичных ключей и двух `Pairing Random`.
7. Четыре: 188 + 188 + 188 + 38 = 602 байта, то есть 600 байт данных и 2 байта длины SDU в первом кадре. MPS равен 188, начальных кредитов 4. После разбора SDU получатель вернул 4 кредита пакетом `LE Flow Control Credit`.
8. В HCI для BR/EDR нет значения `KeyboardDisplay`, оно есть только в SMP. Ядро заменяет его на `DisplayYesNo`.

## Как перезаписать

```bash
lab/run.sh lab/record.sh
```

Ключи, случайные числа и время изменятся, поэтому ответ 6 придётся обновить.

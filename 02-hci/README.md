# Модуль 02 — HCI: язык между хостом и контроллером

HCI — это _контракт_ между BT-чипом и операционной системой. Уметь общаться по HCI напрямую = уметь обходить любой userland-стек и видеть, что _действительно_ происходит. Это самый ценный навык для debugging и reverse engineering.

## Цели модуля

- Понимать формат HCI command, event, ACL, SCO, ISO пакетов байт-за-байтом.
- Уметь читать `btmon`-логи без подсказок инструмента.
- Открывать raw HCI socket из C/Python, посылать любую команду, получать любой event.
- Парсить btsnoop файлы программно.
- Знать структуру vendor-specific HCI и как её разбирать.

## Чтение

- ★ Core Spec **Vol 4 Part E** «Host Controller Interface» — главный документ.
- ★ Core Spec **Vol 4 Part B** (USB), **Part C** (UART) — транспорты.
- BlueZ `doc/hci-protocol.rst`, `doc/btmon-hci-init.rst`.
- `linux/net/bluetooth/hci_core.c`, `hci_event.c`, `hci_sock.c`.
- `bluez/lib/bluetooth/hci.h` — структуры для userspace (в UAPI ядра заголовков Bluetooth нет).

## Поток модуля

1. [warmup.md](warmup.md).
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                                     | Тема                                    |
| -- | -------------------------------------------------------- | --------------------------------------- |
| 03 | [project-03-hci-sniffer.md](project-03-hci-sniffer.md)   | Свой парсер HCI-пакетов              |
| 04 | [project-04-raw-hci.md](project-04-raw-hci.md)           | Raw HCI socket: своя `hcitool`          |
| 05 | [project-05-btsnoop-parser.md](project-05-btsnoop-parser.md) | Парсер btsnoop с GATT-decoder       |

## Критерий завершения

Можете без интернета написать программу: открыть HCI socket, послать `LE Set Scan Parameters` + `LE Set Scan Enable`, и распечатать каждый `LE_Advertising_Report`, расшифровав advertising data (AD-types) согласно спеке.

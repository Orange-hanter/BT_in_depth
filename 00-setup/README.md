# Модуль 00 — Среда разработки

Без воспроизводимой BT-лаборатории дальше не двинемся. Цель: получить набор аппаратных и программных компонентов, на которых будут поставлены все эксперименты курса.

## Что должно быть в конце модуля

### Hardware (минимум)

- Linux-машина или VM с возможностью прокинуть USB.
- Минимум 1 USB BT-донгл (лучше 2 разных производителей — Realtek и Intel/CSR).
- Минимум 1 BT-устройство для тестов: BT-наушники, BT-мышь, BT-клавиатура, BLE-таг (Tile/MiBand/AirTag — любой).

### Hardware (опциональный, для глубоких модулей)

- nRF52840 USB Dongle (~$10) — для роли «GATT-устройства» и для sniffer'а в модуле 09.
- Ubertooth One ($120) — sniffer BR/EDR + LE для модуля 09.
- Raspberry Pi 4/5 с встроенным BT (UART) — для понимания UART-BT-стека.
- ESP32 development board — альтернатива nRF52 для custom-GATT-устройств.

### Software

- Linux 6.6+ (для свежих LE Audio фич — 6.5+ обязательно).
- BlueZ 5.66+ (5.72+ для LE Audio).
- PipeWire 1.0+.
- Tools: `bluez`, `bluez-tools`, `bluetuith` (TUI), `wireshark`, `dpkg-source` (для пересборки BlueZ).
- Headers: `libbluetooth-dev`, `libdbus-1-dev`, `linux-headers-*`.
- Python: `dbus-next`, `bleak`, `pydbus`.

## Поток модуля

1. [warmup.md](warmup.md) — оценить, что уже есть.
2. [project-00-lab.md](project-00-lab.md) — собрать лабораторию.
3. [checkpoint.md](checkpoint.md) — самопроверка.

## Чтение

- BlueZ README, INSTALL.
- `Documentation/admin-guide/sysctl/net.rst`, секция bluetooth.
- BlueZ doc/*.rst в исходниках.

## Бюджет

Полный курс возможен и на минимуме (~$15: один Realtek dongle + одни наушники). С полным набором — ~$200.

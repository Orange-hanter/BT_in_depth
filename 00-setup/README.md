# Модуль 00 — Среда разработки

Без воспроизводимой BT-лаборатории дальше не двинемся. Цель: получить набор аппаратных и программных компонентов, на которых будут поставлены все эксперименты курса.

## Что должно быть в конце модуля

### Hardware (минимум)

- Linux-машина или VM с возможностью прокинуть USB.
- Минимум 1 USB BT-донгл (лучше 2 разных производителей — Realtek и Intel/CSR).
- Минимум 1 BT-устройство для тестов: BT-наушники, BT-мышь, BT-клавиатура, BLE-таг или браслет.

### Hardware (опциональный, для глубоких модулей)

- nRF52840 USB Dongle (~$10) — для роли «GATT-устройства» и для nRF Sniffer в модуле 09.
- Донгл на TI CC2652P (например, Sonoff Zigbee 3.0 USB Dongle Plus, ~$20) — для sniffer'а Sniffle в модуле 09.
- Ubertooth One ($120, снят с производства) — sniffer BR/EDR + LE для модуля 09.
- Raspberry Pi 4/5 с встроенным BT (UART) — для понимания UART-BT-стека.
- ESP32 development board — альтернатива nRF52 для custom-GATT-устройств.

### Software

- Linux 6.6+ (для свежих LE Audio фич — 6.5+ обязательно).
- BlueZ 5.66+ (5.72+ для LE Audio).
- PipeWire 1.0+.
- Tools: `bluez`, `bluez-tools`, `bluetuith` (TUI), `wireshark`, `dpkg-source` (для пересборки BlueZ).
- Headers: `libbluetooth-dev`, `libdbus-1-dev`, `linux-headers-*`.
- Python: `dbus-fast`, `bleak` (в venv).

### Без железа

Большую часть модулей 02–05, uhid из 06 и свой драйвер из 08 можно пройти на [виртуальном стенде](../lab/README.md): два эмулируемых контроллера в ВМ. Нужен только Linux с Docker.

## Поток модуля

1. [warmup.md](warmup.md) — оценить, что уже есть.
2. [project-00-lab.md](project-00-lab.md) — собрать лабораторию.
3. [checkpoint.md](checkpoint.md) — самопроверка.

## Чтение

- BlueZ README, INSTALL.
- BlueZ doc/*.rst в исходниках.

## Бюджет

Полный курс возможен и на минимуме (~$15: один Realtek dongle + одни наушники). С полным набором — ~$200.

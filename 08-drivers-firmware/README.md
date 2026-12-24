# Модуль 08 — BT-драйверы и прошивки

Каждый BT-чип имеет проприетарный firmware. Linux load'ит его при инициализации через vendor-specific HCI команды. Понимание этого слоя — ключ к решению половины «не работает» проблем.

## Цели

- Изучить kernel BT drivers: `btusb`, `hci_uart` и вендорские helpers `btintel`, `btrtl`, `btbcm`, `btqca`, `btmtk`.
- Понять как firmware-blob упакован и загружен.
- Тypинг debug: `dyndbg`, `debugfs`, `dmesg`, `btmon` транспорта.
- Quirks: специальные обходы для определённых USB-ID.
- Написать минимальный driver для гипотетического / реального устройства.

## Чтение

- ★ `linux/drivers/bluetooth/` — все drivers.
- ★ `linux/Documentation/networking/bluetooth/` (если есть).
- ★ `linux-firmware/` repo: https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git
- Vendor docs: Intel, Realtek, Broadcom — release notes к firmware update.

## Поток

1. [warmup.md](warmup.md).
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                                          | Тема                              |
| -- | ------------------------------------------------------------- | --------------------------------- |
| 21 | [project-21-btusb-debug.md](project-21-btusb-debug.md)        | `btusb` tracing и chipset ID      |
| 22 | [project-22-firmware-load.md](project-22-firmware-load.md)    | Firmware: вытащить, понять, заменить |
| 23 | [project-23-custom-driver.md](project-23-custom-driver.md)    | Свой BT kernel driver             |

## Критерий

Можете объяснить, что происходит при `modprobe btusb` для вашего конкретного USB-ID контроллера, какие vendor-команды отсылаются, какие firmware-файлы load'ятся, и где могут быть failure points.

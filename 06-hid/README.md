# Модуль 06 — HID over Bluetooth

Bluetooth HID — это _два_ профиля:
- **HID Profile (BR/EDR)** — на L2CAP PSM 0x0011 (control) и 0x0013 (interrupt). Через `uhid` (`UserspaceHID=true` в `/etc/bluetooth/input.conf`, по умолчанию в свежих BlueZ) или через kernel-module `hidp`.
- **HOGP (HID Over GATT Profile, LE)** — стандартный GATT service 0x1812. Через `uhid`, плагин `profiles/input/hog.c`.

Этот модуль учит debug'ить отвалившиеся клавиатуры/мыши и понимать HID descriptors.

## Цели

- HID Report Descriptor: как читать.
- HID Profile (BR/EDR): процесс подключения, контроль через `hidp`.
- HOGP: HID Service UUID 0x1812, его характеристики (Report, Report Map, HID Info, HID Control Point).
- `/dev/uhid` — userland HID-device creation. Применимо к BT bridging.
- `evdev` / `libinput` — как HID events доходят до приложений.
- Suspend/resume issues с BT-клавиатурами.

## Чтение

- ★ HID 1.11 spec (USB-IF).
- ★ Bluetooth HID Profile spec.
- ★ HOGP spec.
- ★ `Documentation/hid/` в kernel sources.
- ★ `Documentation/hid/uhid.rst`.
- BlueZ `profiles/input/`.

## Поток

1. [warmup.md](warmup.md).
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                              | Тема                                |
| -- | ------------------------------------------------- | ----------------------------------- |
| 15 | [project-15-uhid-virtual.md](project-15-uhid-virtual.md) | Виртуальная клавиатура через uhid|
| 16 | [project-16-debug-hid-device.md](project-16-debug-hid-device.md) | Отладка реальной BT-клавиатуры/мыши|
| 17 | [project-17-emulate-host.md](project-17-emulate-host.md) | Linux как BT-клавиатура для другого хоста|

## Критерий

Можете объяснить, почему ваша конкретная BT-клавиатура «отваливается через 5 минут после suspend», и предложить как минимум 3 разных решения с обоснованием.

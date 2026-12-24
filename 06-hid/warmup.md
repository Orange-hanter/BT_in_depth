# Warmup — Модуль 06

## 1. HID-devices в системе

```bash
cat /proc/bus/input/devices
ls /dev/input/
ls /dev/hidraw*
```

Подсоедини BT-клавиатуру/мышь. Снова посмотри. Что нового?

## 2. evtest

```bash
sudo apt install evtest
sudo evtest /dev/input/eventN
```

Нажми клавишу — увидишь raw events.

## 3. HID Report Descriptor реального устройства

```bash
ls -la /sys/class/hidraw/
# найди свой BT-input
cat /sys/class/hidraw/hidraw0/device/report_descriptor | hexdump -C
```

Это — HID descriptor от device. Пропусти через https://eleccelerator.com/usbdescreqparser/ или `hidrd-convert`:

```bash
sudo apt install hidrd
cat /sys/.../report_descriptor | hidrd-convert -o spec
```

Будут human-readable «Usage Page (Generic Desktop), Usage (Keyboard), ...».

## 4. `hidp` модуль

```bash
modinfo hidp
lsmod | grep hidp
```

`hidp` — kernel-module, обрабатывающий BR/EDR HID profile. Принимает L2CAP-соединения от bluetoothd и создаёт `input_dev`. Используется при `UserspaceHID=false`; в свежих BlueZ по умолчанию `true`, и BR/EDR HID, как и HOGP, идёт через `/dev/uhid`.

## 5. HOGP в bluetoothctl

Подключись к BT-клавиатуре (если LE):

```bash
bluetoothctl info AA:BB:..
# среди UUIDs ищи 1812 — Human Interface Device
```

Если 0x1812 есть — это HOGP.

```bash
bluetoothctl
> connect AA:BB:..
> menu gatt
> list-attributes
# найдёшь 1812-сервис с характеристиками 2A4D (Report), 2A4B (Report Map), 2A4A (HID Info), 2A4C (HID Control Point)
```

## 6. hidraw

```bash
sudo hexdump /dev/hidraw0
# нажми клавишу — будут байты raw HID report
```

Это _до_ парсинга через descriptor. Сравни с evtest, который видит _после_.

## 7. /dev/uhid

```bash
ls -l /dev/uhid     # нужен root или group input
modinfo uhid
```

В project-15 будем создавать виртуальную клавиатуру через этот интерфейс.

## Готов?

Идём в [project-15-uhid-virtual.md](project-15-uhid-virtual.md).

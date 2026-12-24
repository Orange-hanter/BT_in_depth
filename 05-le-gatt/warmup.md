# Warmup — Модуль 05

## 1. Какие LE-устройства рядом?

```bash
bluetoothctl --timeout 30 scan le
bluetoothctl devices
```

Запиши 5 устройств. Для каждого `bluetoothctl info AA:..`. Запиши UUIDs и manufacturer data.

## 2. AD-structure

AD-данные advertisement'а — это серия записей `[len][type][data]`.

Возьми manufacturer data из `info`. Например:
```
ManufacturerData Key: 0x004c    # Apple
ManufacturerData Value: 0x10 0x05 ...
```

Apple's 0x4C — это «iBeacon» или «Find My» подобные сервисы. Поищи в открытых разборах.

## 3. GATT explorer через bluetoothctl

```bash
bluetoothctl
> connect AA:BB:CC:DD:EE:FF
> menu gatt
> list-attributes
> select-attribute /org/bluez/hci0/dev_AA_BB_../service0001/char0003
> attribute-info
> read
> notify on
```

Изучи дерево атрибутов реального device.

## 4. UUIDs SIG-defined

Bluetooth SIG публикует Assigned Numbers. Главные:

- 0x1800 Generic Access service (mandatory).
- 0x1801 Generic Attribute service.
- 0x180A Device Information.
- 0x180F Battery Service.
- 0x180D Heart Rate.
- 0x1812 HID Service (HOGP).
- 0x1819 Location and Navigation.
- 0x181C User Data.
- 0x1825 Object Transfer.
- 0xFD6F Google/Apple Exposure Notification.

Characteristics:
- 0x2A00 Device Name.
- 0x2A01 Appearance.
- 0x2A19 Battery Level.
- 0x2A37 Heart Rate Measurement.
- 0x2A4D HID Report.

Descriptors:
- 0x2902 Client Characteristic Configuration (CCC) — пишешь `0x0001` чтобы включить notify.
- 0x2901 Characteristic User Description.
- 0x2904 Characteristic Presentation Format.

## 5. bleak demo

```bash
python3 -m venv ~/lab/bt/.venv && . ~/lab/bt/.venv/bin/activate
pip install bleak
python -c "
import asyncio
from bleak import BleakScanner
print(asyncio.run(BleakScanner.discover(timeout=8.0)))
"
```

## 6. Подключение к Battery Service

```python
from bleak import BleakClient
import asyncio

async def main():
    async with BleakClient("AA:BB:CC:DD:EE:FF") as c:
        val = await c.read_gatt_char("00002a19-0000-1000-8000-00805f9b34fb")
        print("battery:", val[0], "%")

asyncio.run(main())
```

## 7. nRF52 / ESP32

Если есть железо: прошей его как `peripheral`-пример (nRF Connect SDK / Arduino BLE). Используй как «постоянного партнёра» в курсе.

## Готов?

Идём в [project-12-scan-advertise.md](project-12-scan-advertise.md).

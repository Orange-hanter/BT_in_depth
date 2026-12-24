# Проект 27 — Reverse vendor-протокола приложения

## Цель

Возьми смарт-устройство (умные весы, кофемашина, лампа) и его companion-приложение для phone. Без документации — реверс протокол и напиши свой Linux-клиент.

## Что вы изучите

- Android APK reverse engineering basics.
- Bluetooth API hooking через frida.
- Корреляция captured btsnoop с code в decompiled APK.
- Систематизация vendor-протокола: command/response, encoding, sequence numbers.

## Этапы

### 1. Выбор target

Идеальный candidate:
- Свой собственный.
- Common consumer device.
- Не critical (если случайно сломаешь — не катастрофа).

Примеры: Xiaomi Mi Band, Govee LED strip, Mijia humidifier, Tile, Eufy scale.

### 2. Captures

a) **Android btsnoop**:
- Developer options → Bluetooth HCI snoop log.
- Reset через Toggle Bluetooth.
- Воспроизведи каждую функцию приложения отдельно (open app, view battery, change setting, sync data, ...).
- `adb bugreport`, затем достань из архива `btsnoop_hci.log` (пути — в [warmup.md](warmup.md)).

b) **Свой sniffer (опционально)**:
- nRF Sniffer параллельно — capture air traffic.

c) **MITM (project-25)**: для real-time view.

### 3. APK extraction

```bash
adb shell pm path com.vendor.app
adb pull /data/app/...com.vendor.app.../base.apk
```

### 4. Decompile

```bash
# jadx — best for Java/Kotlin
# релизы: https://github.com/skylot/jadx/releases
jadx -d ./decompiled base.apk

# или apktool для resources
apktool d base.apk -o ./apktool_out
```

### 5. Поиск BLE-related кода

```bash
cd ./decompiled
grep -r "BluetoothGatt" .
grep -r "writeCharacteristic" .
grep -r "<service-uuid>" .
```

Найди классы, использующие `BluetoothGattCharacteristic`. Часто там `byte[]` constants — это и есть команды.

### 6. Frida hook

Установка frida agent на Android (требует root или специальный build):

```bash
adb push frida-server /data/local/tmp/
adb shell "/data/local/tmp/frida-server &"
```

Hook BluetoothGatt.writeCharacteristic:

```javascript
Java.perform(() => {
    const Char = Java.use("android.bluetooth.BluetoothGattCharacteristic");
    const orig = Char.setValue.overload("[B");
    orig.implementation = function (v) {
        console.log("[setValue]", bytesToHex(v));
        return orig.call(this, v);
    };
});
```

Запусти приложение, увидишь, какие байты оно пишет.

### 7. Соберись pattern'ы

Систематизируй в `vendor-proto.md`:

```markdown
## Govee LED strip — protocol notes

### Service UUID: 00010203-0405-0607-0809-0a0b0c0d1910

### Characteristic 00010203-0405-0607-0809-0a0b0c0d2b11 (write):
- Command format: [33 <cmd> <params...> <checksum>]
- Checksum: XOR all bytes except itself
- Commands:
  - 33 01 .. = power state (off=0, on=1)
  - 33 05 02 R G B 00 ... = static color
  - 33 0a .. = brightness
```

### 8. Написать клиент

С знанием протокола — простой Python с bleak:

```python
import asyncio
from functools import reduce
from operator import xor
from bleak import BleakClient

CHAR_UUID = "00010203-..."

async def set_color(addr, r, g, b):
    cmd = bytes([0x33, 0x05, 0x02, r, g, b]).ljust(19, b"\x00")
    cmd += bytes([reduce(xor, cmd)])  # checksum: XOR всех байт
    async with BleakClient(addr) as c:
        await c.write_gatt_char(CHAR_UUID, cmd)

asyncio.run(set_color("AA:..", 255, 0, 0))
```

### 9. Open-source

Если контрибутишь — хорошо. Открытые проекты, что уже сделали это для конкретных устройств:
- `python-miio` (Xiaomi)
- `bleak`-библиотеки организации Bluetooth-Devices на GitHub
- ESPHome custom components
- Home Assistant BLE integrations

## Критерии успеха

- Документация vendor-протокола минимум 3 командами.
- Свой Python-клиент управляет device'ом.
- (Опц.) Открыт PR в community repo с результатами.

## Расширения

- Encryption: некоторые vendors используют app-level crypto. Реверси и его.
- Authentication: handshake часто простой, можно реверсить и обходить.
- Firmware update protocol: понимать, как vendor обновляет device — мощный навык.

## Ресурсы

- `frida.re` docs.
- `jadx` GitHub.
- Examples: `python-miio` source, `bleak` examples.
- talks: «Reverse engineering BLE devices» — много на YouTube.

## Применение

Большинство Home Assistant BLE integrations написаны именно так. Если разовьёшь этот навык — можешь open-source-поддержать любое vendor-устройство, которое тебя интересует.

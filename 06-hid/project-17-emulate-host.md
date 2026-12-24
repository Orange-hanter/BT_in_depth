# Проект 17 — Linux как BT HID host для другого хоста (Linux = keyboard)

## Цель

Превратить Linux в BT-клавиатуру: устройство подключается к телефону / другому компьютеру и отправляет keystrokes. Применение: дистанционное управление, headless server'ами.

## Что вы изучите

- Регистрация HID profile в BlueZ как server (через ProfileManager1 или плагин).
- Структура HID over Bluetooth Profile (PSM 0x0011, 0x0013).
- HID Service Record для SDP.
- Альтернатива: HOGP (HID over GATT) — проще, на LE.
- Tools: `hidclient`, `hidpb`, `keyble`.

## Подходы

### Подход A: HOGP (LE) — проще

Делаешь GATT server (project-14) с HID Service 0x1812:

Mandatory characteristics:
- 0x2A4A HID Information (read-only)
- 0x2A4B Report Map (read-only) — HID Report Descriptor!
- 0x2A4D Report (read/notify) — собственно keystrokes
- 0x2A4C HID Control Point (write-without-response)

Структура:
1. Реализуй GATT server со всеми этими characteristics.
2. В Report Map — Report Descriptor клавиатуры (как из uhid).
3. Advertise с Appearance 0x03C1 (HID Keyboard).
4. Pair с целевым хостом (телефон).
5. Когда хост подписан на Report (через CCC), при каждом «нажатии» эмить notification со state'ом keystroke.

Полный рабочий пример: `bluez/test/example-gatt-server` модифицировать под HID.

Готовое решение: `keyble` или `key-mapper-bt` — посмотри готовые реализации.

### Подход B: BR/EDR HID Profile — сложнее

Bluez должен зарегистрировать HID profile с собственным SDP record. Это требует:
1. Сборка `bluetoothd` с `--enable-deprecated` (или patch).
2. Создание `input.conf`.
3. Альтернатива — `hidclient` (С) или `hidpb` (Python) проекты.

Шаги для `hidclient`:
```bash
git clone https://github.com/Mtillmann/hidclient
cd hidclient && make
sudo ./hidclient
```

### 1. HOGP реализация (рекомендуется)

Базируйся на `templates/gatt-server-skeleton.py`. Добавь:

```python
HID_REPORT_DESCRIPTOR = bytes([
    0x05, 0x01,        # Usage Page (Generic Desktop)
    0x09, 0x06,        # Usage (Keyboard)
    0xA1, 0x01,        # Collection (Application)
    0x05, 0x07,
    0x19, 0xE0, 0x29, 0xE7,
    0x15, 0x00, 0x25, 0x01,
    0x75, 0x01, 0x95, 0x08,
    0x81, 0x02,
    0x95, 0x01, 0x75, 0x08, 0x81, 0x01,
    0x95, 0x05, 0x75, 0x01, 0x05, 0x08,
    0x19, 0x01, 0x29, 0x05,
    0x91, 0x02,
    0x95, 0x01, 0x75, 0x03, 0x91, 0x01,
    0x95, 0x06, 0x75, 0x08, 0x15, 0x00, 0x25, 0x65,
    0x05, 0x07, 0x19, 0x00, 0x29, 0x65, 0x81, 0x00,
    0xC0
])

class HIDInformation(ServiceInterface):
    UUID = "00002a4a-0000-1000-8000-00805f9b34fb"
    # Value: bcdHID(2) | bCountryCode(1) | Flags(1)
    # Flags: bit0 RemoteWake, bit1 NormallyConnectable
    VALUE = bytes([0x11, 0x01, 0x00, 0x03])  # HID 1.11, no country, NormallyConnectable

class ReportMap(ServiceInterface):
    UUID = "00002a4b-0000-1000-8000-00805f9b34fb"
    VALUE = HID_REPORT_DESCRIPTOR

class HIDReport(ServiceInterface):
    UUID = "00002a4d-0000-1000-8000-00805f9b34fb"
    FLAGS = ["read", "notify", "encrypt-read"]
    # 8-byte: modifier + reserved + 6 keycodes
```

### 2. Engage as keyboard

После регистрации:
- Advertise. Phone должен видеть как «BT keyboard».
- Pair.
- На phone'е появится возможность «использовать как клавиатуру».
- Из Python — для каждого keystroke `emit_properties_changed({"Value": [mod, 0, key, 0, 0, 0, 0, 0]})`.

### 3. Стимуляция input

Сделай Python скрипт, который читает stdin и шлёт keystrokes:

```python
import sys

KEYMAP = {'a': 0x04, 'b': 0x05, ..., 'A': (0x02, 0x04)}  # SHIFT+a

for line in sys.stdin:
    for ch in line:
        if ch in KEYMAP:
            mod, key = ...
            send_report(mod, key)
            send_report(0, 0)   # release
```

### 4. Эксперимент

Подключи свой Linux как клавиатуру к Android-телефону. Открой Notes. Напечатай через скрипт «hello world». Прорабатывает!

## Критерии успеха

- Phone детектит Linux как BT-клавиатуру.
- Pair проходит.
- В Notes / любом text field появляются символы из stdin твоего скрипта.
- Минимальная задержка (< 100 мс per character).

## Расширения

- Реализуй BT-мышь HOGP с pointer reports.
- Multi-device: одна Linux-программа поддерживает 2+ хоста (consumer profiles).
- Реализуй macros / remappings.
- Сделай SSH session «as keyboard» — для совсем headless управления.

## Ресурсы

- HOGP spec.
- `keyble`, `hidpb`, `BTkb` — open-source примеры.
- HID Usage Tables 1.4.
- BlueZ `test/example-gatt-server`.

# Проект 25 — MITM через эмуляцию

## Цель

Перехватить и модифицировать traffic между _твоим_ устройством и _твоим_ phone'ом через активный middleman: Linux выступает как фейковый peer для обоих.

⚠ Только для своих устройств и образовательных целей.

## Что вы изучите

- BLE-MITM: Linux advertises с тем же service UUID, что и target, побеждает в race за phone connection.
- Затем Linux подключается к настоящему target и проксирует.
- Tools: `gattacker`, `btlejuice`, `bettercap` (модуль BLE), или собственный на bleak + dbus-fast.

## Этапы

### 1. Подход

```
[Phone] ─ BLE ─ [your Linux] ─ BLE ─ [Real device]
              MITM
```

Phone думает, что общается с device. Device думает, что общается с phone.

Это работает, потому что BLE address не аутентифицируется (без LE SC + bond).

### 2. Шаги

a) **Найти target**. Запиши BD_ADDR, services, all advertisement data.

b) **Подключиться к target** как client (Linux #1).

c) **Имитировать target** как server. Запусти GATT-server на Linux с _теми же_ UUIDs, что target. С _той же_ advertise.

d) **Захватить phone**. Включи разнообразный режим discovery. Phone скорее всего подключится к ближайшему (Linux'у вместо real device).

e) **Forward**. Каждое read/write от phone — проксируй в client-side. Каждое notification от device — копируй в server-side.

### 3. Пример скелет (Python)

```python
import asyncio
from bleak import BleakClient, BleakScanner
from dbus_fast.aio import MessageBus  # для GATT server

async def mitm(target_address):
    # ... bleak to connect to target
    # ... dbus-fast to host GATT server mimicking target

    async def on_read(uuid, options):
        return await client.read_gatt_char(uuid)

    async def on_write(uuid, value, options):
        await client.write_gatt_char(uuid, value)

    # subscribe to all target notifications, forward as server notifies
```

(Полная реализация значительно сложнее — нужно динамически создавать D-Bus characteristics на основе обнаруженных у target'а.)

### 4. Готовые инструменты

- **GATTacker** (https://github.com/securing/gattacker): node.js-based MITM. Не обновляется давно, но идеи актуальны.
- **btlejack**: для capture / jam / hijack.
- **BTLEjuice**: ещё один MITM framework.

### 5. Полученные знания

Через MITM ты увидишь:
- Какие команды phone посылает device (write reqs).
- Какие данные device отдает phone (read / notify).
- В каком порядке.
- Точные значения payload'ов.

Этого достаточно для написания _собственного_ клиента (project-27).

### 6. Защита от MITM

LE Secure Connections + Authenticated pair защищают от него. Just Works pairing — нет.

Если устройство pairing'уется Just Works — оно уязвимо. Если есть Numeric Comparison / Passkey — нет.

### 7. Lawful использование

- Reverse твоего смарт-кухонного гаджета — для написания open-source драйвера.
- Сравнить, что phone shows vs что device отправляет — для понимания.
- Security research своего железа.

Не для перехвата чужого трафика.

## Критерии успеха

- Phone подключился к твоему Linux вместо real device.
- Real-time forwarding работает: операции phone'а вызывают реакцию device'а.
- Лог трафика сохранён для дальнейшего анализа.

## Расширения

- Модификация: меняй значения «на лету». Например, температурный sensor показывает 25°C, ты меняешь на 100°C — phone это покажет.
- Active replay: ничего не пересылай real device, только отвечай phone'у фиктивными данными.

## Ресурсы

- GATTacker code.
- BtleJuice: https://github.com/DigitalSecurity/btlejuice, btlejack: https://github.com/virtualabs/btlejack (оба давно не обновлялись).

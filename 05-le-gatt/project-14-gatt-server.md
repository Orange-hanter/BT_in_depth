# Проект 14 — Свой GATT-сервер

## Цель

Linux как peripheral. Запустить GATT-сервер с custom service и характеристиками (read/write/notify). Подключаться с телефона (nRF Connect) и с другого Linux.

## Что вы изучите

- BlueZ `GattManager1.RegisterApplication`.
- Имплементация `org.bluez.GattService1`, `GattCharacteristic1`, `GattDescriptor1` интерфейсов.
- `org.freedesktop.DBus.ObjectManager` корня application.
- LE Advertising для discoverable.
- Дескриптор CCC (0x2902) и notify.
- BlueZ `AcquireNotify` / `AcquireWrite` — file-descriptor-based path для low-overhead I/O.

## Этапы

### 1. Минимальный сервер на Python

См. `templates/gatt-server-skeleton.py`. Запусти:

```bash
sudo python3 templates/gatt-server-skeleton.py
```

Параллельно `templates/advertise.py` или включи bluetoothctl `advertise on` с UUIDs:

```bash
bluetoothctl
> menu advertise
> uuids 12345678-1234-5678-1234-56789abcdef0
> back
> advertise on
```

С телефоном (nRF Connect) подключись, обнаружь сервис.

### 2. Добавь Battery Service (0x180F)

Стандартизованный, чтобы протестировать со встроенным battery widget на смартфонах:

```python
BATTERY_SVC_UUID = "0000180f-0000-1000-8000-00805f9b34fb"
BATTERY_LEVEL_CHAR_UUID = "00002a19-0000-1000-8000-00805f9b34fb"

class BatteryLevel(ServiceInterface):
    def __init__(self):
        super().__init__("org.bluez.GattCharacteristic1")
        self._level = 73

    @method()
    def ReadValue(self, options: 'a{sv}') -> 'ay':
        return [self._level]
    ...
```

### 3. Add notify

Добавь характеристику с flags `["read", "notify"]`. Дескриптор `0x2902` автоматически добавляется bluez'ем при `notify` flag.

Реализуй `StartNotify` / `StopNotify` методы. Для отправки уведомления используй `PropertiesChanged` сигнал на `Value`:

```python
async def _notify_loop(self):
    while True:
        await asyncio.sleep(1)
        self._value = bytes([random.randint(0, 100)])
        if self._notifying:
            # эмитируем PropertiesChanged
            self.emit_properties_changed({"Value": self._value})
```

`dbus-next` имеет `ServiceInterface.emit_properties_changed`.

### 4. Write handler

Добавь character с flag `"write"`. Реализуй `WriteValue`. Принимай команды от клиента (например, byte 0x01 — LED on, 0x00 — off).

### 5. AcquireWrite / AcquireNotify

Эти методы — для high-throughput сценариев. Bluez создаёт unix-socket pair и отдаёт fd клиенту, чтобы не ходить через D-Bus на каждое write.

```python
@method()
def AcquireWrite(self, options: 'a{sv}') -> 'hq':
    # возвращает file descriptor + MTU
    pass
```

Когда характеристика поддерживает AcquireWrite, bleak/D-Bus client может попросить fd, и писать в socket напрямую. Используется для GATT-based audio (LE Audio через GATT).

### 6. Тест: подключение со второго Linux

С второго хоста запусти `bleak`-клиент из project-13 и проверь:
- Discovery видит твой service.
- Чтение battery level отдаёт 73.
- Подписка на notify даёт поток случайных значений.
- Write меняет state на сервере.

### 7. Pairing required attribute

Сделай характеристику с flag `"encrypt-read"`:

```python
@dbus_property(PropertyAccess.READ)
def Flags(self) -> 'as':
    return ["encrypt-read", "encrypt-write"]
```

Теперь чтение _без_ паринга вернёт `Insufficient Authentication / Encryption`. Pair → можно читать.

## Критерии успеха

- В nRF Connect видны все твои services/characteristics с правильными UUIDs и flags.
- Read возвращает значение.
- Write принимает и обновляет.
- Notify shows live data.
- Encrypted characteristic требует pair.

## Расширения

- Реализуй полный профайл (например, mock Heart Rate Sensor с реальным HRM формат).
- Сделай **HID over GATT** сервер — превращает Linux в виртуальную BT-клавиатуру (см. модуль 06).
- Перенеси с BlueZ D-Bus на raw L2CAP+ATT — _свой_ полный GATT-server без BlueZ.

## Ресурсы

- BlueZ `doc/gatt-api.*`.
- `bluez/test/example-gatt-server` (Python в исходниках).
- `bluez/test/example-advertisement`.
- Core Spec Vol 3 Part G.

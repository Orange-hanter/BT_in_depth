# D-Bus API BlueZ cheatsheet

BlueZ экспонирует основную часть functionality через D-Bus на system bus, под `org.bluez`. Это _главный_ API для интеграции с приложениями.

## Базовая структура

- **Service:** `org.bluez`
- **Object paths:**
  - `/org/bluez` — главный
  - `/org/bluez/hci0` — adapter (контроллер)
  - `/org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF` — устройство
  - `/org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF/serviceXXXX` — GATT service
  - `/org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF/serviceXXXX/charYYYY` — characteristic
  - `/org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF/serviceXXXX/charYYYY/descZZZZ` — descriptor

## Главные интерфейсы

| Объект                                          | Interface                          |
| ----------------------------------------------- | ---------------------------------- |
| `/org/bluez/hciX`                               | `org.bluez.Adapter1`               |
| `/org/bluez`                                    | `org.bluez.AgentManager1`          |
| `/org/bluez`                                    | `org.bluez.ProfileManager1`        |
| `/org/bluez/hciX`                               | `org.bluez.GattManager1`           |
| `/org/bluez/hciX`                               | `org.bluez.LEAdvertisingManager1`  |
| `/org/bluez/hciX/dev_XX_XX_XX_XX_XX_XX`         | `org.bluez.Device1`                |
| `/org/bluez/hciX/dev_.../serviceXXXX`           | `org.bluez.GattService1`           |
| `/org/bluez/hciX/dev_.../serviceXXXX/charYYYY`  | `org.bluez.GattCharacteristic1`    |
| `/org/bluez/hciX/dev_.../serviceXXXX/charYYYY/descZZZZ` | `org.bluez.GattDescriptor1`|

Объекты также реализуют `org.freedesktop.DBus.Properties`. `org.freedesktop.DBus.ObjectManager` есть только на корне `/`.

## Главные методы

### Adapter1

```
StartDiscovery()
StopDiscovery()
RemoveDevice(object)
SetDiscoveryFilter({"Transport": "le", "RSSI": -100, ...})
GetDiscoveryFilters() -> array
ConnectDevice({"Address": ...})   # experimental
```

Properties: `Address`, `AddressType`, `Name`, `Alias`, `Class`, `Powered`, `Discoverable`, `Pairable`, `Discovering`, `UUIDs`.

### Device1

```
Connect()
Disconnect()
ConnectProfile(uuid)
DisconnectProfile(uuid)
Pair()
CancelPairing()
```

Properties: `Address`, `AddressType`, `Name`, `Alias`, `Class`, `Appearance`, `Icon`, `Paired`, `Trusted`, `Blocked`, `Connected`, `WakeAllowed`, `LegacyPairing`, `UUIDs`, `Modalias`, `RSSI`, `TxPower`, `ManufacturerData` (dict), `ServiceData`, `ServicesResolved`.

### GattCharacteristic1

```
ReadValue(options)               # options: {"offset": N, "device": object}
WriteValue(value, options)       # options: {"type": "request"|"command"|"reliable"}
AcquireWrite(options) -> (fd, mtu)
AcquireNotify(options) -> (fd, mtu)
StartNotify()
StopNotify()
Confirm()                        # для indicates
```

Properties: `UUID`, `Service`, `Value`, `WriteAcquired`, `NotifyAcquired`, `Notifying`, `Flags`, `Handle`, `MTU`.

`Flags` — список из: `"broadcast"`, `"read"`, `"write-without-response"`, `"write"`, `"notify"`, `"indicate"`, `"authenticated-signed-writes"`, `"extended-properties"`, `"reliable-write"`, `"writable-auxiliaries"`, `"encrypt-read"`, `"encrypt-write"`, `"encrypt-notify"`, `"encrypt-indicate"`, `"encrypt-authenticated-read"`, `"encrypt-authenticated-write"`, ...

## Командная строка через `busctl`

```bash
busctl tree org.bluez                                # дерево объектов
busctl introspect org.bluez /org/bluez/hci0          # интерфейсы объекта
busctl get-property org.bluez /org/bluez/hci0 org.bluez.Adapter1 Powered
busctl set-property org.bluez /org/bluez/hci0 org.bluez.Adapter1 Powered b true
busctl call org.bluez /org/bluez/hci0 org.bluez.Adapter1 StartDiscovery
busctl call org.bluez /org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF org.bluez.Device1 Connect
```

## Слушать events

```bash
busctl monitor org.bluez                              # все signals
gdbus monitor --system --dest org.bluez               # альтернатива
dbus-monitor --system "sender='org.bluez'"
```

Главные сигналы:
- `org.freedesktop.DBus.Properties.PropertiesChanged` — изменение свойства любого объекта.
- `org.freedesktop.DBus.ObjectManager.InterfacesAdded` — новое устройство / сервис.
- `org.freedesktop.DBus.ObjectManager.InterfacesRemoved` — исчез.

## Из Python (`dbus-next`)

```python
import asyncio
from dbus_next.aio import MessageBus
from dbus_next import BusType

async def main():
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    intro = await bus.introspect("org.bluez", "/org/bluez/hci0")
    obj = bus.get_proxy_object("org.bluez", "/org/bluez/hci0", intro)
    adapter = obj.get_interface("org.bluez.Adapter1")
    await adapter.call_start_discovery()
    await asyncio.sleep(10)
    await adapter.call_stop_discovery()

asyncio.run(main())
```

## Из C (`sd-bus`)

```c
#include <systemd/sd-bus.h>

sd_bus *bus = NULL;
sd_bus_open_system(&bus);

sd_bus_call_method(bus, "org.bluez", "/org/bluez/hci0",
                   "org.bluez.Adapter1", "StartDiscovery",
                   NULL, NULL, "");
```

## Регистрация своих GATT-сервисов (peripheral)

1. Реализуй D-Bus сервис, экспонирующий `org.bluez.GattService1`, `org.bluez.GattCharacteristic1`, и `org.freedesktop.DBus.ObjectManager` на root path.
2. Вызови `org.bluez.GattManager1.RegisterApplication(<root_path>, options)`.
3. BlueZ вызовет твои методы (`ReadValue`, `WriteValue`, ...) на каждый request от центрального.

См. `templates/gatt-server-skeleton.py` и project-14.

## Регистрация profile (BR/EDR custom RFCOMM)

```
org.bluez.ProfileManager1.RegisterProfile(path, uuid, options)
```

Через `options` указываются `Channel`, `PSM`, `Role` (server/client), `RequireAuthentication`, ...

## Регистрация LE advertisement

```
org.bluez.LEAdvertisingManager1.RegisterAdvertisement(path, options)
```

Объект path должен реализовать `org.bluez.LEAdvertisement1` со свойствами `Type`, `ServiceUUIDs`, `ManufacturerData`, `LocalName`, ...

## Документация

`bluez/doc/` в исходниках содержит по файлу на интерфейс: `org.bluez.Adapter.rst`, `org.bluez.Device.rst` и т.д. (до переезда на rst — `adapter-api.txt`, `device-api.txt`). Они же ставятся как man-страницы: `man org.bluez.Adapter`.

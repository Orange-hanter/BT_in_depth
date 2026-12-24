# Проект 06 — D-Bus тур по `org.bluez`

## Цель

Написать на Python (`dbus-next`) приложение `bt-cli`, выполняющее минимум:
- list adapters and devices;
- scan N seconds, печатать каждое обнаруженное устройство live;
- subscribe to PropertiesChanged и логировать изменения;
- connect / disconnect / pair конкретное устройство.

## Что вы изучите

- `org.bluez.Adapter1`: `StartDiscovery`, `SetDiscoveryFilter`, `RemoveDevice`.
- `org.bluez.Device1`: `Connect`, `Pair`, `Disconnect`, `ConnectProfile`.
- `org.freedesktop.DBus.ObjectManager`: `GetManagedObjects`, `InterfacesAdded`, `InterfacesRemoved`.
- `org.freedesktop.DBus.Properties`: `PropertiesChanged`.
- Async модель `dbus-next` (asyncio).

## Этапы

### 1. Skeleton CLI

```python
#!/usr/bin/env python3
import asyncio
import argparse
from dbus_next.aio import MessageBus
from dbus_next import BusType

BLUEZ = "org.bluez"

async def get_om(bus):
    intro = await bus.introspect(BLUEZ, "/")
    obj = bus.get_proxy_object(BLUEZ, "/", intro)
    return obj.get_interface("org.freedesktop.DBus.ObjectManager")

async def list_devices(bus):
    om = await get_om(bus)
    objs = await om.call_get_managed_objects()
    for path, ifaces in objs.items():
        if "org.bluez.Device1" in ifaces:
            p = ifaces["org.bluez.Device1"]
            addr = p.get("Address").value if "Address" in p else "?"
            name = p.get("Name").value if "Name" in p else "?"
            connected = p.get("Connected").value if "Connected" in p else False
            print(f"  {addr}  {name!r:30}  connected={connected}  {path}")

async def main():
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    await list_devices(bus)

asyncio.run(main())
```

### 2. `scan` команда

```python
async def scan(bus, seconds, transport="auto"):
    intro = await bus.introspect(BLUEZ, "/org/bluez/hci0")
    obj = bus.get_proxy_object(BLUEZ, "/org/bluez/hci0", intro)
    adapter = obj.get_interface("org.bluez.Adapter1")

    # filter
    flt = {}
    if transport != "auto":
        from dbus_next import Variant
        flt["Transport"] = Variant("s", transport)  # "le", "bredr", "auto"
    await adapter.call_set_discovery_filter(flt)

    # subscribe InterfacesAdded
    om = await get_om(bus)
    def on_added(path, ifaces):
        if "org.bluez.Device1" in ifaces:
            d = ifaces["org.bluez.Device1"]
            addr = d.get("Address").value if "Address" in d else "?"
            name = d.get("Name").value if "Name" in d else d.get("Alias").value if "Alias" in d else "?"
            rssi = d.get("RSSI").value if "RSSI" in d else None
            print(f"[FOUND] {addr}  rssi={rssi}  name={name!r}")
    om.on_interfaces_added(on_added)

    await adapter.call_start_discovery()
    await asyncio.sleep(seconds)
    await adapter.call_stop_discovery()
```

### 3. `connect AA:BB:CC:DD:EE:FF`

```python
async def connect(bus, address):
    # путь объекта: /org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF
    path = f"/org/bluez/hci0/dev_{address.replace(':', '_')}"
    intro = await bus.introspect(BLUEZ, path)
    obj = bus.get_proxy_object(BLUEZ, path, intro)
    dev = obj.get_interface("org.bluez.Device1")
    await dev.call_connect()
    print(f"connected {address}")
```

### 4. Listener: PropertiesChanged

Подпишись на PropertiesChanged всех Device1, чтобы видеть изменения состояния:

```python
async def listen(bus):
    om = await get_om(bus)
    objs = await om.call_get_managed_objects()
    for path, ifaces in objs.items():
        if "org.bluez.Device1" not in ifaces:
            continue
        intro = await bus.introspect(BLUEZ, path)
        obj = bus.get_proxy_object(BLUEZ, path, intro)
        props = obj.get_interface("org.freedesktop.DBus.Properties")
        def make_cb(p):
            def cb(iface, changed, _invalidated):
                for k, v in changed.items():
                    print(f"[CHG] {p} {iface}.{k} = {v.value}")
            return cb
        props.on_properties_changed(make_cb(path))
    await asyncio.Future()
```

### 5. CLI dispatcher

```python
def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list")
    s = sub.add_parser("scan"); s.add_argument("--seconds", type=int, default=10); s.add_argument("--transport", default="auto")
    c = sub.add_parser("connect"); c.add_argument("address")
    sub.add_parser("listen")
    args = ap.parse_args()
    asyncio.run(_dispatch(args))
```

### 6. Тестирование

```bash
./bt-cli list
./bt-cli scan --seconds 15 --transport le
./bt-cli connect AA:BB:CC:DD:EE:FF
./bt-cli listen
```

Параллельно `btmon` — увидишь, что D-Bus вызовы транслируются в HCI commands.

## Критерии успеха

- Все 4 команды работают.
- При live изменении (рядом подсоединили устройство) `listen` выдаёт событие.
- Поддерживает оба transport-фильтра.
- Без exceptions при отсутствии устройства / при разрыве.

## Расширения

- Добавь `info AA:BB:..` — печатать все свойства Device1 + UUIDs.
- Добавь `connect-profile AA:BB:.. <uuid>`.
- Имитируй `bluetoothctl` — REPL.
- Перепиши на C+sd-bus.

## Ресурсы

- BlueZ `doc/org.bluez.Adapter.rst`, `doc/org.bluez.Device.rst`.
- `dbus-next` docs: https://python-dbus-next.readthedocs.io/. Последний коммит — 2024 год; поддерживаемый форк с тем же API — [`dbus-fast`](https://github.com/Bluetooth-Devices/dbus-fast).
- `bluetoothctl` source — `bluez/client/main.c`.

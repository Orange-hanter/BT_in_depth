#!/usr/bin/env python3
"""Проверка проекта 32: доступ к атрибутам и приватный адрес.

  gatt-access.py server [hci1]                    — четыре характеристики с разной защитой
  gatt-access.py client [hci0] [CAP] [nopair]     — найти "lab-adv", сопрячь, прочитать все

CAP — возможности агента: KeyboardDisplay (по умолчанию) или NoInputNoOutput.
nopair — только подключиться: ключ уже есть либо его отсутствие и проверяется.
Рекламу "lab-adv" запускает templates/advertise.py. Агент подтверждает числа сам,
поэтому годится только для стенда.
"""
import asyncio
import sys

from dbus_fast import BusType, DBusError, Variant
from dbus_fast.aio import MessageBus
from dbus_fast.service import PropertyAccess, ServiceInterface, dbus_property, method

BASE = "12345678-1234-5678-1234-56789abcdf0"
FLAGS = ["read", "encrypt-read", "encrypt-authenticated-read", "secure-read"]
APP = "/com/example/access"
DEVICE = "org.bluez.Device1"
CHAR = "org.bluez.GattCharacteristic1"


class Service(ServiceInterface):
    def __init__(self):
        super().__init__("org.bluez.GattService1")

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> "s":  # noqa: F722
        return BASE + "0"

    @dbus_property(PropertyAccess.READ)
    def Primary(self) -> "b":  # noqa: F722
        return True


class Characteristic(ServiceInterface):
    def __init__(self, number, flag):
        super().__init__(CHAR)
        self.number, self.flag = number, flag

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> "s":  # noqa: F722
        return BASE + str(self.number)

    @dbus_property(PropertyAccess.READ)
    def Service(self) -> "o":  # noqa: F722
        return APP + "/service0"

    @dbus_property(PropertyAccess.READ)
    def Flags(self) -> "as":  # noqa: F722
        return [self.flag]

    @method()
    def ReadValue(self, options: "a{sv}") -> "ay":  # noqa: F722
        print(f"ReadValue {self.flag}")
        return bytes([self.number])


class Agent(ServiceInterface):
    def __init__(self):
        super().__init__("org.bluez.Agent1")

    @method()
    def RequestConfirmation(self, device: "o", passkey: "u"):  # noqa: F821
        print(f"confirm {passkey:06d} for {device}")

    @method()
    def RequestAuthorization(self, device: "o"):  # noqa: F821
        print(f"authorize {device}")

    @method()
    def AuthorizeService(self, device: "o", uuid: "s"):  # noqa: F821
        pass

    @method()
    def Cancel(self):
        print("cancel")

    @method()
    def Release(self):
        pass


async def iface(bus, path, name):
    node = await bus.introspect("org.bluez", path, validate_property_names=False)
    return bus.get_proxy_object("org.bluez", path, node).get_interface(name)


async def connect_bus(capability=None):
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    if capability:
        bus.export("/lab/agent", Agent())
        manager = await iface(bus, "/org/bluez", "org.bluez.AgentManager1")
        await manager.call_register_agent("/lab/agent", capability)
        await manager.call_request_default_agent("/lab/agent")
    return bus


async def server(adapter):
    bus = await connect_bus()
    bus.export(APP + "/service0", Service())
    for number, flag in enumerate(FLAGS, 1):
        bus.export(f"{APP}/service0/char{number}", Characteristic(number, flag))
    manager = await iface(bus, "/org/bluez/" + adapter, "org.bluez.GattManager1")
    await manager.call_register_application(APP, {})
    print("registered")
    await asyncio.Future()


async def find(om, adapter):
    """Путь устройства с именем lab-adv, которое рекламируется сейчас (есть RSSI)."""
    for _ in range(100):
        for path, ifaces in (await om.call_get_managed_objects()).items():
            props = ifaces.get(DEVICE, {})
            if path.startswith(f"/org/bluez/{adapter}/") and "RSSI" in props \
                    and props.get("Alias", Variant("s", "")).value == "lab-adv":
                return path
        await asyncio.sleep(0.1)
    sys.exit("lab-adv не найден за 10 с")


async def client(adapter, capability, pair):
    # На стенде обе стороны обслуживает один bluetoothd, и запросы подтверждения приходят
    # одновременно. Агент отвечает на один запрос за раз, поэтому агентов два: агент
    # соединения, вызвавшего Pair(), и агент по умолчанию для второй стороны.
    bus = await connect_bus(capability)
    other = await connect_bus(capability)
    central = await iface(bus, "/org/bluez/" + adapter, "org.bluez.Adapter1")
    om = await iface(bus, "/", "org.freedesktop.DBus.ObjectManager")
    await central.call_set_discovery_filter({"Transport": Variant("s", "le")})
    await central.call_start_discovery()
    path = await find(om, adapter)
    await central.call_stop_discovery()
    device = await iface(bus, path, DEVICE)

    async def state(when):
        print(f"{when}: {await device.get_address()} {await device.get_address_type()} "
              f"paired={await device.get_paired()} connected={await device.get_connected()}")

    await state("found")
    try:
        await asyncio.wait_for(device.call_pair() if pair else device.call_connect(), 15)
    except (DBusError, asyncio.TimeoutError) as e:
        print(f"{'pair' if pair else 'connect'}: {e or 'нет ответа'}")
    for _ in range(30):
        if await device.get_services_resolved():
            break
        await asyncio.sleep(0.1)
    await state("connected" if await device.get_connected() else "failed")

    for char_path, ifaces in sorted((await om.call_get_managed_objects()).items()):
        props = ifaces.get(CHAR)
        if not props or not char_path.startswith(path) or not props["UUID"].value.startswith(BASE):
            continue
        flag = FLAGS[int(props["UUID"].value[-1]) - 1]
        char = await iface(bus, char_path, CHAR)
        try:
            value = (await asyncio.wait_for(char.call_read_value({}), 4)).hex()
        except (DBusError, asyncio.TimeoutError) as e:
            value = f"error: {e or 'нет ответа'}"
        print(f"read {flag}, client sees {props['Flags'].value}: {value}")
    await state("end")
    if await device.get_connected():
        await device.call_disconnect()
        await asyncio.sleep(0.5)
    other.disconnect()


if __name__ == "__main__":
    role, *rest = sys.argv[1:] or [""]
    pairing = "nopair" not in rest
    rest = [a for a in rest if a != "nopair"]
    try:
        if role == "server":
            asyncio.run(server(rest[0] if rest else "hci1"))
        elif role == "client":
            asyncio.run(client(rest[0] if rest else "hci0",
                               rest[1] if len(rest) > 1 else "KeyboardDisplay", pairing))
        else:
            sys.exit(__doc__)
    except KeyboardInterrupt:
        pass

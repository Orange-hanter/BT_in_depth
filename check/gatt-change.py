#!/usr/bin/env python3
"""Проверка проекта 33: сервер, который меняет таблицу атрибутов.

  gatt-change.py server [hci1]          — сервис ...e200; по SIGUSR1 добавляет или убирает ...e100
  gatt-change.py client ADDR [hci0]     — подключиться и показать handle сервисов ...eX00

При каждом изменении сервис ...e200 регистрируется заново и получает другие handle.
"""
import asyncio
import signal
import sys

from ble import connect
from dbus_fast import BusType
from dbus_fast.aio import MessageBus
from dbus_fast.service import PropertyAccess, ServiceInterface, dbus_property, method

PREFIX = "12345678-1234-5678-1234-56789abce"


class Service(ServiceInterface):
    def __init__(self, number):
        super().__init__("org.bluez.GattService1")
        self.uuid = f"{PREFIX}{number}00"

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> "s":  # noqa: F722
        return self.uuid

    @dbus_property(PropertyAccess.READ)
    def Primary(self) -> "b":  # noqa: F722
        return True


class Characteristic(ServiceInterface):
    def __init__(self, number, service):
        super().__init__("org.bluez.GattCharacteristic1")
        self.number, self.service = number, service

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> "s":  # noqa: F722
        return f"{PREFIX}{self.number}01"

    @dbus_property(PropertyAccess.READ)
    def Service(self) -> "o":  # noqa: F722
        return self.service

    @dbus_property(PropertyAccess.READ)
    def Flags(self) -> "as":  # noqa: F722
        return ["read"]

    @method()
    def ReadValue(self, options: "a{sv}") -> "ay":  # noqa: F722
        return bytes([self.number])


async def server(adapter):
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    path = "/org/bluez/" + adapter
    obj = bus.get_proxy_object("org.bluez", path, await bus.introspect("org.bluez", path))
    manager = obj.get_interface("org.bluez.GattManager1")
    for number in (1, 2):
        root = f"/com/example/app{number}/service0"
        bus.export(root, Service(number))
        bus.export(root + "/char0", Characteristic(number, root))
    await manager.call_register_application("/com/example/app2", {})
    print("registered e200")

    change = asyncio.Event()
    asyncio.get_running_loop().add_signal_handler(signal.SIGUSR1, change.set)
    extra = False
    while True:
        await change.wait()
        change.clear()
        await manager.call_unregister_application("/com/example/app2")
        if extra:
            await manager.call_unregister_application("/com/example/app1")
        else:
            await manager.call_register_application("/com/example/app1", {})
        await manager.call_register_application("/com/example/app2", {})
        extra = not extra
        print("changed: e100", "added" if extra else "removed")


async def client(address, adapter):
    async with connect(address, adapter) as c:
        for service in c.services:
            for char in service.characteristics:
                if service.uuid.startswith(PREFIX):
                    value = (await c.read_gatt_char(char)).hex()
                    # handle в BlueZ — номер объявления, значение лежит в следующем атрибуте
                    print(f"service {service.uuid[-4:]} value handle 0x{char.handle + 1:04x}: {value}")


if __name__ == "__main__":
    role, *rest = sys.argv[1:] or [""]
    try:
        if role == "server":
            asyncio.run(server(rest[0] if rest else "hci1"))
        elif role == "client" and rest:
            asyncio.run(client(rest[0], rest[1] if len(rest) > 1 else "hci0"))
        else:
            sys.exit(__doc__)
    except KeyboardInterrupt:
        pass

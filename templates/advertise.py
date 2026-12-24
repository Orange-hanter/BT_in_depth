#!/usr/bin/env python3
"""advertise.py — LE advertisement через BlueZ.

Создаёт advertisement-объект на D-Bus, регистрирует через LEAdvertisingManager1.
Запуск: sudo python3 advertise.py [hci0]
"""
import asyncio
import sys
from dbus_fast.aio import MessageBus
from dbus_fast.service import ServiceInterface, method, dbus_property, PropertyAccess
from dbus_fast import BusType, Variant

ADAPTER = "/org/bluez/" + (sys.argv[1] if len(sys.argv) > 1 else "hci0")
ADV_PATH = "/com/example/adv0"


class Advertisement(ServiceInterface):
    def __init__(self):
        super().__init__("org.bluez.LEAdvertisement1")

    @dbus_property(PropertyAccess.READ)
    def Type(self) -> "s":  # noqa: F722
        return "peripheral"

    @dbus_property(PropertyAccess.READ)
    def LocalName(self) -> "s":  # noqa: F722
        return "lab-adv"

    @dbus_property(PropertyAccess.READ)
    def ServiceUUIDs(self) -> "as":  # noqa: F722
        return ["12345678-1234-5678-1234-56789abcdef0"]

    @dbus_property(PropertyAccess.READ)
    def ManufacturerData(self) -> "a{qv}":  # noqa: F722
        # 0xFFFF — test/example company. payload = b'\x01\x02\x03'
        return {0xFFFF: Variant("ay", b"\x01\x02\x03")}

    @method()
    def Release(self):
        print("Release() called")


async def main():
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    bus.export(ADV_PATH, Advertisement())
    intro = await bus.introspect("org.bluez", ADAPTER)
    obj = bus.get_proxy_object("org.bluez", ADAPTER, intro)
    advman = obj.get_interface("org.bluez.LEAdvertisingManager1")
    await advman.call_register_advertisement(ADV_PATH, {})
    print("advertising. Ctrl-C to stop.")
    try:
        await asyncio.Future()
    finally:
        await advman.call_unregister_advertisement(ADV_PATH)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass

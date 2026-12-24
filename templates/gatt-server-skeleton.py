#!/usr/bin/env python3
"""gatt-server-skeleton.py — минимальный GATT-сервер через BlueZ D-Bus.

Экспонирует один сервис с одной характеристикой (read/write/notify).
Запуск: sudo python3 gatt-server-skeleton.py

Зависимости: pip install dbus-next
"""
import asyncio
import struct
from dbus_next.aio import MessageBus
from dbus_next.service import ServiceInterface, method, dbus_property, signal, PropertyAccess
from dbus_next import BusType, Variant

SERVICE_UUID = "12345678-1234-5678-1234-56789abcdef0"
CHAR_UUID    = "12345678-1234-5678-1234-56789abcdef1"

BLUEZ = "org.bluez"
ADAPTER_PATH = "/org/bluez/hci0"

APP_PATH      = "/com/example/gatt"
SERVICE_PATH  = f"{APP_PATH}/service0"
CHAR_PATH     = f"{SERVICE_PATH}/char0"


class Service(ServiceInterface):
    def __init__(self):
        super().__init__("org.bluez.GattService1")
        self._uuid = SERVICE_UUID
        self._primary = True

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> "s":  # noqa: F722
        return self._uuid

    @dbus_property(PropertyAccess.READ)
    def Primary(self) -> "b":  # noqa: F722
        return self._primary


class Characteristic(ServiceInterface):
    def __init__(self):
        super().__init__("org.bluez.GattCharacteristic1")
        self._uuid = CHAR_UUID
        self._service = SERVICE_PATH
        self._flags = ["read", "write", "notify"]
        self._value = b"\x00"
        self._notifying = False

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> "s":  # noqa: F722
        return self._uuid

    @dbus_property(PropertyAccess.READ)
    def Service(self) -> "o":  # noqa: F722
        return self._service

    @dbus_property(PropertyAccess.READ)
    def Flags(self) -> "as":  # noqa: F722
        return self._flags

    @dbus_property(PropertyAccess.READ)
    def Notifying(self) -> "b":  # noqa: F722
        return self._notifying

    @method()
    def ReadValue(self, options: "a{sv}") -> "ay":  # noqa: F722
        print(f"ReadValue called, returning {self._value.hex()}")
        return list(self._value)

    @method()
    def WriteValue(self, value: "ay", options: "a{sv}"):  # noqa: F722
        self._value = bytes(value)
        print(f"WriteValue: {self._value.hex()}")

    @method()
    def StartNotify(self):
        self._notifying = True
        print("StartNotify")

    @method()
    def StopNotify(self):
        self._notifying = False
        print("StopNotify")


class ObjectManager(ServiceInterface):
    """org.freedesktop.DBus.ObjectManager на корне application."""
    def __init__(self, service: Service, char: Characteristic):
        super().__init__("org.freedesktop.DBus.ObjectManager")
        self._service = service
        self._char = char

    @method()
    def GetManagedObjects(self) -> "a{oa{sa{sv}}}":  # noqa: F722
        return {
            SERVICE_PATH: {
                "org.bluez.GattService1": {
                    "UUID":    Variant("s", SERVICE_UUID),
                    "Primary": Variant("b", True),
                }
            },
            CHAR_PATH: {
                "org.bluez.GattCharacteristic1": {
                    "UUID":    Variant("s", CHAR_UUID),
                    "Service": Variant("o", SERVICE_PATH),
                    "Flags":   Variant("as", ["read", "write", "notify"]),
                }
            },
        }


async def main():
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    svc, char = Service(), Characteristic()
    bus.export(APP_PATH, ObjectManager(svc, char))
    bus.export(SERVICE_PATH, svc)
    bus.export(CHAR_PATH, char)

    # Регистрация приложения в BlueZ
    intro = await bus.introspect(BLUEZ, ADAPTER_PATH)
    obj = bus.get_proxy_object(BLUEZ, ADAPTER_PATH, intro)
    gattman = obj.get_interface("org.bluez.GattManager1")
    await gattman.call_register_application(APP_PATH, {})

    print("Registered. Connect with: bluetoothctl menu gatt list-attributes")
    await asyncio.Future()  # wait forever


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass

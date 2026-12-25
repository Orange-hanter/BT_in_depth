#!/usr/bin/env python3
"""gatt-server-skeleton.py — минимальный GATT-сервер через BlueZ D-Bus.

Экспонирует один сервис с одной характеристикой (read/write/notify).
После подписки клиента значение растёт на 1 каждую секунду.
Запуск: sudo python3 gatt-server-skeleton.py [hci0]

Зависимости: pip install dbus-fast
"""
import asyncio
import sys
from dbus_fast.aio import MessageBus
from dbus_fast.service import ServiceInterface, method, dbus_property, PropertyAccess
from dbus_fast import BusType, DBusError

SERVICE_UUID = "12345678-1234-5678-1234-56789abcdef0"
CHAR_UUID    = "12345678-1234-5678-1234-56789abcdef1"

BLUEZ = "org.bluez"
ADAPTER_PATH = "/org/bluez/" + (sys.argv[1] if len(sys.argv) > 1 else "hci0")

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
        self._notify_task = None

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

    @dbus_property(PropertyAccess.READ)
    def Value(self) -> "ay":  # noqa: F722
        return self._value

    def set_value(self, value: bytes):
        self._value = value
        if self._notifying:
            # PropertiesChanged на Value — так BlueZ узнаёт, что пора слать notification
            self.emit_properties_changed({"Value": value})

    async def _notify_loop(self):
        while True:
            await asyncio.sleep(1)
            self.set_value(bytes([(self._value[0] + 1) & 0xFF if self._value else 0]))

    @method()
    def ReadValue(self, options: "a{sv}") -> "ay":  # noqa: F722
        # Длинное значение клиент читает частями: каждая часть — новый вызов со своим offset
        offset = options["offset"].value if "offset" in options else 0
        if offset > len(self._value):
            raise DBusError("org.bluez.Error.InvalidOffset", "offset past the end")
        value = self._value[offset:]
        print(f"ReadValue called, returning {value.hex()}")
        return value  # для "ay" dbus-fast принимает только bytes, не list

    @method()
    def WriteValue(self, value: "ay", options: "a{sv}"):  # noqa: F722
        self.set_value(bytes(value))
        print(f"WriteValue: {self._value.hex()}")

    @method()
    def StartNotify(self):
        if self._notifying:
            return
        self._notifying = True
        self._notify_task = asyncio.get_running_loop().create_task(self._notify_loop())
        print("StartNotify")

    @method()
    def StopNotify(self):
        self._notifying = False
        if self._notify_task:
            self._notify_task.cancel()
            self._notify_task = None
        print("StopNotify")


async def main():
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    # org.freedesktop.DBus.ObjectManager писать не нужно: на GetManagedObjects
    # dbus-fast отвечает сам и собирает свойства всех объектов ниже APP_PATH.
    bus.export(SERVICE_PATH, Service())
    bus.export(CHAR_PATH, Characteristic())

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

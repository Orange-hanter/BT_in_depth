#!/usr/bin/env python3
"""Проверка проекта 31: скорость notifications.

  gatt-stream.py server [hci0]                    — сервер, пишет в сокет из AcquireNotify
  gatt-stream.py client ADDR [hci0] [ПАКЕТОВ]     — просит N пакетов и считает скорость

Клиент записывает в характеристику число пакетов (uint32, little-endian), сервер отправляет
ровно столько. Без такого предела очередь растёт в bluetoothd: он читает сокет сразу,
а в эфир данные уходят медленнее. Первые 4 байта пакета — его номер, по нему видны потери.
"""
import asyncio
import socket
import struct
import sys
import time

from bleak import BleakClient, BleakScanner
from dbus_fast import BusType
from dbus_fast.aio import MessageBus
from dbus_fast.service import PropertyAccess, ServiceInterface, dbus_property, method

SERVICE_UUID = "12345678-1234-5678-1234-56789abcde00"
STREAM_UUID = "12345678-1234-5678-1234-56789abcde01"
APP = "/com/example/stream"


class Service(ServiceInterface):
    def __init__(self):
        super().__init__("org.bluez.GattService1")

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> "s":  # noqa: F722
        return SERVICE_UUID

    @dbus_property(PropertyAccess.READ)
    def Primary(self) -> "b":  # noqa: F722
        return True


class Stream(ServiceInterface):
    def __init__(self):
        super().__init__("org.bluez.GattCharacteristic1")
        self.sock = self.peer = self.task = None
        self.mtu = 23

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> "s":  # noqa: F722
        return STREAM_UUID

    @dbus_property(PropertyAccess.READ)
    def Service(self) -> "o":  # noqa: F722
        return APP + "/service0"

    @dbus_property(PropertyAccess.READ)
    def Flags(self) -> "as":  # noqa: F722
        return ["write", "notify"]

    @dbus_property(PropertyAccess.READ)
    def NotifyAcquired(self) -> "b":  # noqa: F722
        # само наличие свойства говорит BlueZ, что вместо StartNotify можно взять сокет
        return self.sock is not None

    @method()
    def AcquireNotify(self, options: "a{sv}") -> "hq":  # noqa: F722
        self.mtu = options["mtu"].value
        for s in (self.sock, self.peer):
            if s:
                s.close()
        self.sock, self.peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        self.sock.setblocking(False)
        print(f"AcquireNotify: MTU {self.mtu}")
        return [self.peer.fileno(), self.mtu]

    @method()
    def WriteValue(self, value: "ay", options: "a{sv}"):  # noqa: F722
        count, = struct.unpack("<I", value)
        self.task = asyncio.get_running_loop().create_task(self.send(count))

    async def send(self, count):
        loop = asyncio.get_running_loop()
        # Заголовок Handle Value Notification — 3 байта, но двум Linux-машинам BlueZ шлёт
        # Handle Multiple Value Notification с заголовком 5 и лишнее молча отрезает.
        # Значение атрибута не бывает длиннее 512 байт. 4 байта занимает номер пакета.
        pad = bytes(min(self.mtu - 5, 512) - 4)
        for n in range(count):
            await loop.sock_sendall(self.sock, struct.pack("<I", n) + pad)
        print(f"sent {count}")


async def server(adapter):
    bus = await MessageBus(bus_type=BusType.SYSTEM, negotiate_unix_fd=True).connect()
    bus.export(APP + "/service0", Service())
    bus.export(APP + "/service0/char0", Stream())
    path = "/org/bluez/" + adapter
    obj = bus.get_proxy_object("org.bluez", path, await bus.introspect("org.bluez", path))
    await obj.get_interface("org.bluez.GattManager1").call_register_application(APP, {})
    print("registered")
    await asyncio.Future()


async def client(address, adapter, count):
    seen, times, size = [], [], 0
    done = asyncio.Event()

    def on_data(_char, data):
        nonlocal size
        times.append(time.monotonic())
        seen.append(struct.unpack_from("<I", data)[0])
        size += len(data)
        if seen[-1] == count - 1:
            done.set()

    device = await BleakScanner.find_device_by_address(address, 10, bluez={"adapter": adapter})
    if device is None:
        sys.exit(f"{address}: не найден за 10 с")
    async with BleakClient(device, bluez={"adapter": adapter}) as c:
        await c.start_notify(STREAM_UUID, on_data)
        await c.write_gatt_char(STREAM_UUID, struct.pack("<I", count), response=True)
        try:
            await asyncio.wait_for(done.wait(), 60)
        except asyncio.TimeoutError:
            print("последний пакет не пришёл за 60 с")
        if len(seen) < 2:
            sys.exit("данных нет")
        # первый пакет открывает интервал измерения, поэтому его байты не считаем
        length = size // len(seen)
        rate = (size - length) * 8 / (times[-1] - times[0]) / 1000
        print(f"payload {length} B, received {len(seen)}/{count}, "
              f"in order: {seen == sorted(seen)}, {rate:.0f} kbit/s")


if __name__ == "__main__":
    role, *rest = sys.argv[1:] or [""]
    try:
        if role == "server":
            asyncio.run(server(rest[0] if rest else "hci0"))
        elif role == "client" and rest:
            asyncio.run(client(rest[0], rest[1] if len(rest) > 1 else "hci0",
                               int(rest[2]) if len(rest) > 2 else 2000))
        else:
            sys.exit(__doc__)
    except KeyboardInterrupt:
        pass

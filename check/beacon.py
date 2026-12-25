#!/usr/bin/env python3
"""Проверка проекта 12: маяки iBeacon и Eddystone-URL.

  beacon.py advertise ibeacon|eddystone [hci1]   — рекламировать до Ctrl-C
  beacon.py scan [hci0] [СЕКУНД]                 — найти и разобрать
"""
import asyncio
import struct
import sys
import uuid

from bleak import BleakScanner
from dbus_fast import BusType, Variant
from dbus_fast.aio import MessageBus
from dbus_fast.service import PropertyAccess, ServiceInterface, dbus_property, method

APPLE = 0x004C
EDDYSTONE = "0000feaa-0000-1000-8000-00805f9b34fb"
SCHEMES = ["http://www.", "https://www.", "http://", "https://"]
SUFFIXES = [".com/", ".org/", ".edu/", ".net/", ".info/", ".biz/", ".gov/",
            ".com", ".org", ".edu", ".net", ".info", ".biz", ".gov"]


def ibeacon(proximity: uuid.UUID, major: int, minor: int, power: int) -> bytes:
    """Данные после company ID. major и minor — big-endian, в отличие от полей Bluetooth."""
    return b"\x02\x15" + proximity.bytes + struct.pack(">HHb", major, minor, power)


def parse_ibeacon(data: bytes):
    if len(data) != 23 or data[:2] != b"\x02\x15":
        return None                             # у Apple много других форматов с тем же company ID
    major, minor, power = struct.unpack(">HHb", data[18:])
    return f"iBeacon {uuid.UUID(bytes=data[2:18])} major={major} minor={minor} power={power}"


def eddystone_url(url: str, power: int) -> bytes:
    scheme = next(i for i, s in enumerate(SCHEMES) if url.startswith(s))
    rest = url[len(SCHEMES[scheme]):].encode()
    for code, suffix in enumerate(SUFFIXES):    # варианты с «/» идут раньше
        rest = rest.replace(suffix.encode(), bytes([code]))
    return struct.pack("<BbB", 0x10, power, scheme) + rest


def parse_eddystone(data: bytes):
    if len(data) < 3 or data[0] != 0x10 or data[2] >= len(SCHEMES):
        return None                             # 0x00 — UID, 0x20 — TLM, 0x30 — EID
    rest = "".join(SUFFIXES[b] if b < len(SUFFIXES) else chr(b) for b in data[3:])
    return f"Eddystone-URL {SCHEMES[data[2]] + rest!r} power={struct.unpack('b', data[1:2])[0]}"


class Beacon(ServiceInterface):
    def __init__(self, kind):
        super().__init__("org.bluez.LEAdvertisement1")
        self.kind = kind

    @dbus_property(PropertyAccess.READ)
    def Type(self) -> "s":  # noqa: F722
        return "broadcast"

    @dbus_property(PropertyAccess.READ)
    def ServiceUUIDs(self) -> "as":  # noqa: F722
        return [EDDYSTONE] if self.kind == "eddystone" else []

    @dbus_property(PropertyAccess.READ)
    def ManufacturerData(self) -> "a{qv}":  # noqa: F722
        if self.kind != "ibeacon":
            return {}
        proximity = uuid.UUID("12345678-1234-5678-1234-56789abcdef0")
        return {APPLE: Variant("ay", ibeacon(proximity, 1, 258, -59))}

    @dbus_property(PropertyAccess.READ)
    def ServiceData(self) -> "a{sv}":  # noqa: F722
        if self.kind != "eddystone":
            return {}
        return {EDDYSTONE: Variant("ay", eddystone_url("https://example.com/bt", -20))}

    @method()
    def Release(self):
        pass


async def advertise(kind, adapter):
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    bus.export("/com/example/beacon", Beacon(kind))
    path = "/org/bluez/" + adapter
    obj = bus.get_proxy_object("org.bluez", path, await bus.introspect("org.bluez", path))
    manager = obj.get_interface("org.bluez.LEAdvertisingManager1")
    await manager.call_register_advertisement("/com/example/beacon", {})
    print("advertising", kind)
    await asyncio.Future()


async def scan(adapter, seconds):
    seen = set()

    def on_adv(device, adv):
        line = parse_ibeacon(adv.manufacturer_data.get(APPLE, b"")) \
            or parse_eddystone(adv.service_data.get(EDDYSTONE, b""))
        if line and (device.address, line) not in seen:
            seen.add((device.address, line))
            print(device.address, line)

    async with BleakScanner(on_adv, bluez={"adapter": adapter}):
        await asyncio.sleep(seconds)


if __name__ == "__main__":
    args = sys.argv[1:] + [""]
    try:
        if args[0] == "advertise" and args[1] in ("ibeacon", "eddystone"):
            asyncio.run(advertise(args[1], args[2] or "hci1"))
        elif args[0] == "scan":
            asyncio.run(scan(args[1] or "hci0", float(args[2] if len(args) > 3 else 5)))
        else:
            sys.exit(__doc__)
    except KeyboardInterrupt:
        pass

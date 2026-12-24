#!/usr/bin/env python3
"""Сопрягает hci0 с hci1 внутри стенда: pair.py le|bredr.

Обе стороны обслуживает один bluetoothd, поэтому агент отвечает на запросы обеих
и сразу подтверждает числа. В своём коде число должен сверять человек.
"""
import asyncio
import sys

from dbus_fast import BusType, Variant
from dbus_fast.aio import MessageBus
from dbus_fast.service import ServiceInterface, method

AGENT = "/lab/agent"
CENTRAL = "/org/bluez/hci0"
PERIPHERAL = "/org/bluez/hci1"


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
        print(f"service {uuid} for {device}")

    @method()
    def Cancel(self):
        print("cancel")

    @method()
    def Release(self):
        pass


async def iface(bus, path, name):
    node = await bus.introspect("org.bluez", path, validate_property_names=False)
    return bus.get_proxy_object("org.bluez", path, node).get_interface(name)


async def main(transport):
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    bus.export(AGENT, Agent())
    manager = await iface(bus, "/org/bluez", "org.bluez.AgentManager1")
    await manager.call_register_agent(AGENT, "KeyboardDisplay")
    await manager.call_request_default_agent(AGENT)

    central = await iface(bus, CENTRAL, "org.bluez.Adapter1")
    peripheral = await iface(bus, PERIPHERAL, "org.bluez.Adapter1")
    await peripheral.set_pairable(True)
    if transport == "bredr":
        await peripheral.set_discoverable(True)
    target = (await peripheral.get_address()).replace(":", "_")
    path = f"{CENTRAL}/dev_{target}"

    await central.call_set_discovery_filter({"Transport": Variant("s", transport)})
    await central.call_start_discovery()
    om = await iface(bus, "/", "org.freedesktop.DBus.ObjectManager")
    for _ in range(100):
        if path in await om.call_get_managed_objects():
            break
        await asyncio.sleep(0.1)
    else:
        sys.exit(f"{path}: не найден за 10 с")
    await central.call_stop_discovery()

    device = await iface(bus, path, "org.bluez.Device1")
    await asyncio.wait_for(device.call_pair(), 20)
    await asyncio.sleep(2)   # поиск сервисов после pairing
    print("paired:", await device.get_paired(), "bonded:", await device.get_bonded())
    await device.call_disconnect()
    await asyncio.sleep(0.5)
    if transport == "bredr":
        await peripheral.set_discoverable(False)


asyncio.run(main(sys.argv[1]))

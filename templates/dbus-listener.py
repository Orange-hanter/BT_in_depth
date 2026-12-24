#!/usr/bin/env python3
"""dbus-listener.py — слушать BlueZ-события через D-Bus signals.

Печатает каждое изменение свойств любого BT-объекта.
Запуск: python3 dbus-listener.py
"""
import asyncio
from dbus_next.aio import MessageBus
from dbus_next import BusType


async def main():
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()

    # Подписаться на ObjectManager.InterfacesAdded/Removed на /
    intro = await bus.introspect("org.bluez", "/")
    proxy = bus.get_proxy_object("org.bluez", "/", intro)
    om = proxy.get_interface("org.freedesktop.DBus.ObjectManager")

    def on_added(path, ifaces):
        print(f"[ADDED] {path}")
        for name, props in ifaces.items():
            for k, v in props.items():
                print(f"    {name}: {k} = {v.value}")

    def on_removed(path, ifaces):
        print(f"[REMOVED] {path} {ifaces}")

    om.on_interfaces_added(on_added)
    om.on_interfaces_removed(on_removed)

    # Также подписаться на PropertiesChanged для всех существующих объектов.
    managed = await om.call_get_managed_objects()
    for path, ifaces in managed.items():
        intro2 = await bus.introspect("org.bluez", path)
        po = bus.get_proxy_object("org.bluez", path, intro2)
        try:
            props = po.get_interface("org.freedesktop.DBus.Properties")
            def make_cb(p):
                def cb(iface, changed, invalidated):
                    for k, v in changed.items():
                        print(f"[CHG] {p} {iface}.{k} = {v.value}")
                return cb
            props.on_properties_changed(make_cb(path))
        except Exception:
            pass

    print("listening for BlueZ events. Ctrl-C to quit.")
    await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass

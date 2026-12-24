#!/usr/bin/env python3
"""dbus-listener.py — слушать BlueZ-события через D-Bus signals.

Печатает каждое изменение свойств любого BT-объекта.
Запуск: python3 dbus-listener.py
"""
import asyncio
from dbus_fast.aio import MessageBus
from dbus_fast import BusType
from dbus_fast.errors import DBusError, InterfaceNotFoundError


async def main():
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()

    # Подписаться на ObjectManager.InterfacesAdded/Removed на /
    intro = await bus.introspect("org.bluez", "/")
    proxy = bus.get_proxy_object("org.bluez", "/", intro)
    om = proxy.get_interface("org.freedesktop.DBus.ObjectManager")

    watched = set()
    tasks = set()

    async def watch(path):
        """Подписаться на PropertiesChanged объекта path (один раз)."""
        if path in watched:
            return
        watched.add(path)
        try:
            # В описаниях BlueZ бывают имена, которые dbus-fast по умолчанию отвергает
            node = await bus.introspect("org.bluez", path, validate_property_names=False)
            props = bus.get_proxy_object("org.bluez", path, node).get_interface(
                "org.freedesktop.DBus.Properties")
        except InterfaceNotFoundError:
            return   # у объекта нет свойств, следить не за чем (например, /org/bluez)
        except DBusError as e:
            watched.discard(path)
            print(f"[SKIP] {path}: {e}")
            return

        def on_changed(iface, changed, _invalidated):
            for k, v in changed.items():
                print(f"[CHG] {path} {iface}.{k} = {v.value!r}")

        props.on_properties_changed(on_changed)

    # Значения печатаем через !r: имя и manufacturer data приходят из эфира,
    # в них могут быть управляющие последовательности терминала.
    def on_added(path, ifaces):
        print(f"[ADDED] {path}")
        for name, props in ifaces.items():
            for k, v in props.items():
                print(f"    {name}: {k} = {v.value!r}")
        task = asyncio.get_running_loop().create_task(watch(path))
        tasks.add(task)  # без ссылки задачу может собрать GC
        task.add_done_callback(tasks.discard)

    def on_removed(path, ifaces):
        print(f"[REMOVED] {path} {ifaces}")

    om.on_interfaces_added(on_added)
    om.on_interfaces_removed(on_removed)

    # Объекты, которые уже существуют.
    for path in await om.call_get_managed_objects():
        await watch(path)

    print("listening for BlueZ events. Ctrl-C to quit.")
    await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass

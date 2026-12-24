#!/usr/bin/env python3
"""gatt-client-skeleton.py — GATT-клиент: connect, discover, read/write/notify.

Использует bleak — самый удобный кросс-платформенный BLE-клиент.
Установка: pip install bleak

Запуск: ./gatt-client-skeleton.py AA:BB:CC:DD:EE:FF [hci0]
"""
import asyncio
import sys

from bleak import BleakClient, BleakScanner


async def discover():
    print("scanning 5s...")
    # RSSI лежит в AdvertisementData: из BLEDevice его убрали в bleak 1.0
    found = await BleakScanner.discover(timeout=5.0, return_adv=True)
    for d, adv in found.values():
        # имя задаёт чужое устройство: !r экранирует управляющие последовательности терминала
        print(f"  {d.address}  rssi={adv.rssi}  {adv.local_name or d.name or '<no name>'!r}")


async def interact(address: str, adapter: str):
    async with BleakClient(address, bluez={"adapter": adapter}) as client:
        print("connected")
        for svc in client.services:
            print(f"[Service] {svc.uuid}")
            for char in svc.characteristics:
                flags = ",".join(char.properties)
                print(f"  [Char] {char.uuid} ({flags}) handle={char.handle}")
                if "read" in char.properties:
                    try:
                        val = await client.read_gatt_char(char)
                        print(f"      value: {val.hex()}")
                    except Exception as e:
                        print(f"      read error: {e}")
                for desc in char.descriptors:
                    print(f"      [Desc] {desc.uuid} handle={desc.handle}")

        # Пример: подписаться на первую notify-характеристику
        for svc in client.services:
            for char in svc.characteristics:
                if "notify" in char.properties:
                    print(f"\nsubscribing to {char.uuid}...")
                    def handler(_sender, data):
                        print(f"  NOTIFY: {data.hex()}")
                    await client.start_notify(char, handler)
                    await asyncio.sleep(15)
                    await client.stop_notify(char)
                    return


def main():
    if len(sys.argv) < 2:
        asyncio.run(discover())
    else:
        asyncio.run(interact(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "hci0"))


if __name__ == "__main__":
    main()

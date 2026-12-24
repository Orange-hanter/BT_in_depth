#!/usr/bin/env python3
"""gatt-client-skeleton.py — GATT-клиент: connect, discover, read/write/notify.

Использует bleak — самый удобный кросс-платформенный BLE-клиент.
Установка: pip install bleak

Запуск: ./gatt-client-skeleton.py AA:BB:CC:DD:EE:FF
"""
import asyncio
import sys

from bleak import BleakClient, BleakScanner


async def discover():
    print("scanning 5s...")
    devices = await BleakScanner.discover(timeout=5.0)
    for d in devices:
        print(f"  {d.address}  rssi={d.rssi}  {d.name or '<no name>'}")


async def interact(address: str):
    async with BleakClient(address) as client:
        print(f"connected, MTU={client.mtu_size}")
        for svc in client.services:
            print(f"[Service] {svc.uuid}")
            for char in svc.characteristics:
                flags = ",".join(char.properties)
                print(f"  [Char] {char.uuid} ({flags}) handle={char.handle}")
                if "read" in char.properties:
                    try:
                        val = await client.read_gatt_char(char.uuid)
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
                    await client.start_notify(char.uuid, handler)
                    await asyncio.sleep(15)
                    await client.stop_notify(char.uuid)
                    return


def main():
    if len(sys.argv) < 2:
        asyncio.run(discover())
    else:
        asyncio.run(interact(sys.argv[1]))


if __name__ == "__main__":
    main()

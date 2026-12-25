"""Подключение для примеров на bleak."""
import asyncio
import sys
from contextlib import asynccontextmanager

from bleak import BleakClient, BleakScanner
from bleak.exc import BleakError


@asynccontextmanager
async def connect(address, adapter):
    """BleakClient с тремя попытками.

    BlueZ может ответить на Connect() раньше, чем сообщит Connected=True. bleak 3.1 тогда
    считает, что связь оборвалась, и отключается сам. На стенде, где эфир без задержек,
    это случается часто; повтор помогает.
    """
    for attempt in range(3):
        device = await BleakScanner.find_device_by_address(address, 10, bluez={"adapter": adapter})
        if device is None:
            sys.exit(f"{address}: не найден за 10 с")
        client = BleakClient(device, bluez={"adapter": adapter})
        try:
            await client.connect()
            break
        except BleakError as e:
            print(f"попытка {attempt + 1}: {e}")
            await asyncio.sleep(1)
    else:
        sys.exit(f"{address}: не подключиться")
    try:
        yield client
    finally:
        await client.disconnect()

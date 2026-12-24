#!/usr/bin/env python3
"""btsnoop-parser.py — минимальный парсер btsnoop v1.

Формат: https://fte.com/.../BT_Snoop_File_Format.htm
- Header: 8 байт magic "btsnoop\0" + 4 байта version (1) + 4 байта datalink-type (1001 HCI uart).
- Record: 24 байта header + payload.

Запуск: ./btsnoop-parser.py session.snoop
"""
import struct
import sys
from datetime import datetime, timezone

# Эпоха btsnoop — 1970-01-01 00:00:00 UTC, но timestamp = microseconds since
# midnight 1 Jan 0 AD (Gregorian). Смещение: 0xE03ABABAA0DAC32C00 (см. spec).
BTSNOOP_EPOCH_OFFSET_US = 0x00DCDDB30F2F8000  # microseconds


def parse(fname):
    with open(fname, "rb") as f:
        magic = f.read(8)
        if magic != b"btsnoop\x00":
            print("Not a btsnoop file", file=sys.stderr)
            return
        version, datalink = struct.unpack(">II", f.read(8))
        print(f"# btsnoop v{version} datalink={datalink}")

        idx = 0
        while True:
            hdr = f.read(24)
            if len(hdr) < 24:
                break
            (orig_len, incl_len, flags, drops, ts_us) = struct.unpack(">IIIIq", hdr)
            payload = f.read(incl_len)
            direction = "host->ctl" if (flags & 0x01) == 0 else "ctl->host"
            pkt_type = (flags >> 1) & 0x7f  # HCI packet type indicator
            ts_unix_us = ts_us - BTSNOOP_EPOCH_OFFSET_US
            ts = datetime.fromtimestamp(ts_unix_us / 1_000_000, tz=timezone.utc)
            print(f"{idx:6d} {ts.isoformat()} {direction} len={incl_len} flags=0x{flags:08x} {payload[:16].hex()}…")
            idx += 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} file.snoop", file=sys.stderr)
        sys.exit(2)
    parse(sys.argv[1])

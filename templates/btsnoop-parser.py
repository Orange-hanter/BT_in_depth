#!/usr/bin/env python3
"""btsnoop-parser.py — минимальный парсер btsnoop v1.

Формат: https://fte.com/webhelpii/sodera/Content/Technical_Information/BT_Snoop_File_Format.htm
- Header: 8 байт magic "btsnoop\\0" + 4 байта version (1) + 4 байта datalink-type.
- Record: 24 байта header + payload.

Смысл поля flags и первого байта payload зависит от datalink-type:
- 1001 HCI (H1): типа пакета в payload нет, он выводится из flags;
- 1002 HCI UART (H4): первый байт payload — тип пакета (так пишет Android);
- 2001 Linux Monitor: flags = индекс адаптера << 16 | opcode (так пишет btmon -w).

Запуск: ./btsnoop-parser.py session.snoop
"""
import signal
import struct
import sys
from datetime import datetime, timedelta, timezone

# Timestamp — микросекунды от 0 года н.э. Константа — это 1970-01-01 в той же шкале.
UNIX_EPOCH_US = 0x00DCDDB30F2F8000
UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

DLT_HCI, DLT_UART, DLT_MONITOR = 1001, 1002, 2001

H4_TYPES = {0x01: "CMD", 0x02: "ACL", 0x03: "SCO", 0x04: "EVT", 0x05: "ISO"}

# bluez/src/shared/btsnoop.h, BTSNOOP_OPCODE_*
MONITOR_OPCODES = {
    0: "NEW_INDEX", 1: "DEL_INDEX", 2: "CMD >", 3: "EVT <",
    4: "ACL >", 5: "ACL <", 6: "SCO >", 7: "SCO <",
    8: "OPEN_INDEX", 9: "CLOSE_INDEX", 10: "INDEX_INFO", 11: "VENDOR_DIAG",
    12: "SYSTEM_NOTE", 13: "USER_LOGGING", 14: "CTRL_OPEN", 15: "CTRL_CLOSE",
    16: "CTRL_CMD", 17: "CTRL_EVT", 18: "ISO >", 19: "ISO <",
}


def describe(datalink, flags, payload):
    """Вернуть (адаптер, вид пакета, данные). '>' — host->controller, '<' — обратно."""
    if datalink == DLT_MONITOR:
        opcode = flags & 0xFFFF
        return flags >> 16, MONITOR_OPCODES.get(opcode, f"opcode {opcode}"), payload

    arrow = "<" if flags & 0x01 else ">"
    if datalink == DLT_UART and payload:
        kind = H4_TYPES.get(payload[0], f"type 0x{payload[0]:02x}")
        return 0, f"{kind} {arrow}", payload[1:]
    if flags & 0x02:
        return 0, "EVT <" if flags & 0x01 else "CMD >", payload
    return 0, f"DATA {arrow}", payload


def records(f):
    while True:
        hdr = f.read(24)
        if not hdr:
            return
        if len(hdr) < 24:
            raise ValueError("обрезанный заголовок записи")
        _orig_len, incl_len, flags, _drops, ts_us = struct.unpack(">IIIIq", hdr)
        payload = f.read(incl_len)
        if len(payload) < incl_len:
            raise ValueError("обрезанный payload записи")
        yield flags, UNIX_EPOCH + timedelta(microseconds=ts_us - UNIX_EPOCH_US), payload


def parse(fname):
    with open(fname, "rb") as f:
        header = f.read(16)
        if len(header) < 16 or header[:8] != b"btsnoop\x00":
            raise ValueError("это не btsnoop-файл")
        version, datalink = struct.unpack(">II", header[8:])
        print(f"# btsnoop v{version} datalink={datalink}")
        if datalink not in (DLT_HCI, DLT_UART, DLT_MONITOR):
            raise ValueError(f"datalink {datalink} не поддержан")

        for idx, (flags, ts, payload) in enumerate(records(f)):
            hci, kind, data = describe(datalink, flags, payload)
            dump = data[:16].hex() + ("…" if len(data) > 16 else "")
            print(f"{idx:6d} {ts.isoformat()} hci{hci} {kind:<12} len={len(data)} {dump}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} file.snoop", file=sys.stderr)
        sys.exit(2)
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)   # тихий выход при `| head`
    try:
        parse(sys.argv[1])
    except BrokenPipeError:   # вывод закрыли раньше: btsnoop-parser.py f.snoop | head
        os._exit(0)
    except (OSError, ValueError) as e:
        print(f"{sys.argv[1]}: {e}", file=sys.stderr)
        sys.exit(1)

#!/usr/bin/env python3
"""Проверка проекта 33: Database Hash из кэша BlueZ.

  db-hash.py test       — пример из Core Spec, Vol 3 Part G, приложение B
  db-hash.py ФАЙЛ       — посчитать по /var/lib/bluetooth/<адаптер>/cache/<устройство>
                          и сравнить с сохранённым значением

Hash = AES-CMAC с нулевым ключом. AES берётся из ядра через AF_ALG (модуль algif_hash).
"""
import re
import socket
import struct
import sys

BASE = "-0000-1000-8000-00805f9b34fb"
HASH_UUID = "00002b2a" + BASE


def cmac(data: bytes) -> bytes:
    with socket.socket(socket.AF_ALG, socket.SOCK_SEQPACKET) as alg:
        alg.bind(("hash", "cmac(aes)"))
        alg.setsockopt(socket.SOL_ALG, socket.ALG_SET_KEY, bytes(16))
        op, _ = alg.accept()
        with op:
            op.sendall(data)
            return op.recv(16)


def uuid(text: str) -> bytes:
    """UUID в порядке эфира: 2 байта для назначенных SIG, 16 для остальных."""
    if text.startswith("0000") and text.endswith(BASE):
        return bytes.fromhex(text[4:8])[::-1]
    return bytes.fromhex(text.replace("-", ""))[::-1]


def parse(lines, skip_ccc=False):
    """Строки кэша -> (байты для CMAC, сохранённый hash)."""
    message, stored = b"", None
    for line in sorted(lines):
        handle, value = line.strip().split("=")
        head, fields = struct.pack("<H", int(handle, 16)), value.split(":")
        if fields[0] in ("2800", "2801"):                   # сервис: UUID
            message += head + uuid(f"0000{fields[0]}{BASE}") + uuid(fields[-1])
        elif fields[0] == "2803":                           # характеристика: properties, handle, UUID
            message += head + b"\x03\x28" + bytes([int(fields[2], 16)])
            message += struct.pack("<H", int(fields[1], 16)) + uuid(fields[-1])
            if fields[-1] == HASH_UUID and len(fields) == 5:
                stored = fields[3]
        elif fields[0] == "2802":
            sys.exit("included services здесь не разбираются")
        elif re.match(r"0000290[0-5]-", fields[-1]):        # дескриптор: значение входит только у 0x2900
            if not (skip_ccc and fields[-1].startswith("00002902")):
                message += head + uuid(fields[-1])
    return message, stored


def main(arg):
    if arg == "test":
        message = bytes.fromhex(
            "01000028 0018 02000328 0a 0300 002a 04000328 02 0500 012a 06000028 0118"
            "07000328 20 0800 052a 09000229 0a000328 0a 0b00 292b 0c000328 02 0d00 2a2b"
            "0e000028 0818 0f000228 1400 1600 0f18 10000328 a2 1100 182a 12000229 13000029 0000"
            "14000128 0f18 15000328 02 1600 192a")
        assert cmac(message).hex() == "f1ca2d48ecf58bac8a8830bbb9fba990"
        print("db-hash: ok")
        return 0
    text = open(arg, encoding="utf-8").read().split("[Attributes]")[1].split("\n[")[0]
    lines = [line for line in text.splitlines() if line]
    message, stored = parse(lines)
    print("stored          ", stored)
    print("по спецификации ", cmac(message).hex())
    if cmac(message).hex() == stored:
        print("match")
        return 0
    # BlueZ 5.82 пропускает дескрипторы 0x2902, хотя спецификация включает их handle и тип
    got = cmac(parse(lines, skip_ccc=True)[0]).hex()
    print("без CCC (0x2902)", got)
    print("match without CCC" if got == stored else "MISMATCH")
    return got != stored


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)

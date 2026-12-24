#!/usr/bin/env python3
"""Проверка проекта 32: Resolvable Private Address.

  rpa.py test                 — пример из Core Spec, Vol 3 Part H, D.7
  rpa.py gen IRK              — новый RPA
  rpa.py resolve IRK ADDR     — принадлежит ли адрес владельцу IRK
  rpa.py bluez IRK            — перевернуть ключ из /var/lib/bluetooth/.../info

IRK — 32 hex-цифры, старший байт первым, как в спецификации. AES берётся из ядра
через AF_ALG (модуль algif_skcipher), внешние библиотеки не нужны.
"""
import os
import socket
import sys


def aes128(key: bytes, block: bytes) -> bytes:
    with socket.socket(socket.AF_ALG, socket.SOCK_SEQPACKET) as alg:
        alg.bind(("skcipher", "ecb(aes)"))
        alg.setsockopt(socket.SOL_ALG, socket.ALG_SET_KEY, key)
        op, _ = alg.accept()
        with op:
            op.sendmsg_afalg([block], op=socket.ALG_OP_ENCRYPT)
            return op.recv(16)


def ah(irk: bytes, prand: bytes) -> bytes:
    """hash = младшие 24 бита AES-128(IRK, 104 нулевых бита || prand)."""
    return aes128(irk, bytes(13) + prand)[-3:]


def generate(irk: bytes) -> str:
    while True:
        r = bytearray(os.urandom(3))
        r[0] = r[0] & 0x3F | 0x40              # старшие биты 01 — тип «resolvable»
        rest = int.from_bytes(r, "big") & 0x3FFFFF
        if 0 < rest < 0x3FFFFF:                # все нули и все единицы запрещены
            return (bytes(r) + ah(irk, bytes(r))).hex(":").upper()


def resolve(irk: bytes, address: str) -> bool:
    raw = bytes.fromhex(address.replace(":", ""))
    return raw[0] >> 6 == 0b01 and ah(irk, raw[:3]) == raw[3:]


def main(args):
    if args == ["test"]:
        irk = bytes.fromhex("ec0234a357c8ad05341010a60a397d9b")
        assert ah(irk, bytes.fromhex("708194")).hex() == "0dfbaa"
        assert resolve(irk, "70:81:94:0D:FB:AA") and not resolve(irk, "70:81:94:0D:FB:AB")
        assert resolve(irk, generate(irk))
        print("rpa: ok")
    elif len(args) == 2 and args[0] == "gen":
        print(generate(bytes.fromhex(args[1])))
    elif len(args) == 2 and args[0] == "bluez":
        print(bytes.fromhex(args[1])[::-1].hex())
    elif len(args) == 3 and args[0] == "resolve":
        ok = resolve(bytes.fromhex(args[1]), args[2])
        print("resolved" if ok else "not resolved")
        return not ok
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

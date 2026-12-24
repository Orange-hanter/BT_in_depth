# Warmup — Модуль 04

## 1. L2CAP в `linux/`

```bash
less ~/src/linux/include/net/bluetooth/l2cap.h
less /usr/include/bluetooth/l2cap.h
less ~/src/linux/net/bluetooth/l2cap_core.c | head -150
```

`sockaddr_l2` — структура для bind/connect.

## 2. PSM vs CID

В L2CAP:
- **PSM (Protocol/Service Multiplexer)** — «порт сервиса». При connection-request указывает, какой сервис нужен. Стандартизированные PSM: 0x0001 SDP, 0x0003 RFCOMM, 0x0007 BNEP, 0x000F TCS_BIN, 0x0011 HID Ctrl, 0x0013 HID Intr, 0x0015 UPnP, 0x0017 AVCTP, 0x0019 AVDTP.
  - User-defined PSM (BR/EDR): odd-numbered, > 0x1000.
  - LE PSM: 0x0001-0x007F назначает SIG, 0x0080-0x00FF dynamic.
- **CID (Channel ID)** — handle конкретного канала. Назначается при connection.

## 3. Открыть L2CAP-socket пример

```bash
# из примеров BlueZ
ls ~/src/bluez/tools/l2test.c
less ~/src/bluez/tools/l2test.c | head -80
```

## 4. ACL packet flow для L2CAP

При создании L2CAP-связи:

1. (BR/EDR) ядро → controller: `Create_Connection`. После `Connection_Complete` есть ACL.
2. На ACL — L2CAP signaling on CID 0x0001 (BR/EDR) или 0x0005 (LE).
3. L2CAP command: `Connection_Request` (BR/EDR) с PSM. Peer отвечает с `Connection_Response` и source/destination CID.
4. Затем `Configuration_Request` — MTU, режимы (ERTM / Streaming / Basic).
5. После `Configuration_Response`(success) канал open. Можно `read/write`.

## 5. Проверь kernel-state соединений

```bash
hcitool con 2>/dev/null      # legacy
# или mgmt-side:
sudo btmgmt -i 0 con
sudo btmgmt -i 0 conn-info AA:BB:CC:DD:EE:FF
ls /sys/kernel/debug/bluetooth/hci0/  # требует CONFIG_DEBUG_FS
```

## 6. RFCOMM в `/dev/`

```bash
ls /dev/rfcomm*       # обычно нет, появляется по rfcomm bind
modinfo rfcomm
```

## 7. SCO

```bash
modinfo bluetooth | grep -i sco    # SCO — часть модуля bluetooth, не отдельный модуль
# проверь что HCI поддерживает SCO:
hciconfig hci0 features
```

SCO работает на отдельных HCI handle'ах, отдельных пакетов (0x03 vs ACL 0x02 в H4).

## Готов?

Идём в [project-09-l2cap-server.md](project-09-l2cap-server.md).

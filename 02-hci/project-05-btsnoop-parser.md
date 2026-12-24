# Проект 05 — btsnoop parser с GATT-decoder

## Цель

Развить parser из project-03 до полноценного, который:
- читает любой btsnoop-файл (v1 и v2);
- декодирует HCI + L2CAP + ATT + SMP;
- группирует пакеты по connection_handle;
- выдаёт human-readable отчёт.

## Что вы изучите

- btsnoop формат (header, record).
- ACL recombination (packet boundary flag).
- GATT-сессия как timeline через connection handle.
- Простой ATT-protocol парсер: Read_Request / Response, Notify, etc.

## Этапы

### 1. Формат btsnoop

Header (16 байт):
- 8 байт magic: `b'btsnoop\x00'`
- 4 байта version: big-endian, обычно `1`
- 4 байта datalink-type: BE, `1001` = HCI uart (большинство Linux btsnoop), `1002` = HCI BSCP, etc.

Record (24 + payload):
- 4 байта original_length (BE).
- 4 байта included_length (BE) (часто == original).
- 4 байта packet_flags (BE):
  - bit 0: direction (0 host→ctl, 1 ctl→host).
  - bit 1: command_or_event (0 data, 1 command/event).
  - bits 2..7: reserved или packet type indicator.
- 4 байта cumulative_drops (BE).
- 8 байт timestamp_microseconds (BE, signed). Эпоха — `0xE03ABABAA0DAC32C` (microseconds c 01.01.0 AD; см. spec).
- N байт payload.

Linux btmon добавляет однобайтовый префикс с типом пакета (как H4). Парсер должен это учитывать.

### 2. ACL recombination

Для ACL-данных:
- PB Flag (PB bit в handle word):
  - 0b00 (0): First non-automatically-flushable packet.
  - 0b01 (1): Continuing fragment.
  - 0b10 (2): First automatically-flushable packet.
  - 0b11 (3): Complete (LE).

Реассемблирование:
```python
pending = {}  # handle -> bytes
for pkt in acl_packets:
    if pkt.pb in (0, 2, 3):
        pending[pkt.handle] = pkt.payload
    elif pkt.pb == 1:
        pending[pkt.handle] += pkt.payload
    if len(pending[pkt.handle]) >= expected_l2cap_total:
        yield (handle, pending[pkt.handle])
```

### 3. Группировка по handle

Каждый `Connection_Complete` / `LE_Connection_Complete` event создаёт handle. `Disconnection_Complete` — закрывает.

Веди map `handle → conn_info` с:
- BD_ADDR peer'а.
- LE vs BR/EDR.
- timeline_packets.

### 4. GATT timeline

Для каждого ATT-пакета на CID=0x0004:
- Decode opcode.
- Если Read_Request — запиши handle, ждёшь Response.
- Если Notification — это outgoing notify от server.
- При Write_Request — handle + value.

В отчёте:

```
== Connection 0x0040 (LE, AA:BB:CC:DD:EE:FF) ==
  t=12.345  ATT Exchange_MTU_Request (MTU=512)
  t=12.350  ATT Exchange_MTU_Response (MTU=247)
  t=12.400  ATT Read_By_Group_Type_Request 0x0001-0xFFFF type=0x2800
  t=12.450  ATT Read_By_Group_Type_Response (3 services)
  ...
  t=13.100  ATT Handle_Value_Notification handle=0x002a value=01 02 03
```

### 5. SMP-парсер

CID=0x0006 (LE) или 0x0007 (BR/EDR).

Opcode'ы:
- 0x01 Pairing_Request
- 0x02 Pairing_Response
- 0x03 Pairing_Confirm
- 0x04 Pairing_Random
- 0x05 Pairing_Failed
- 0x06 Encryption_Information (LTK)
- 0x07 Master_Identification (EDIV+Rand)
- 0x08 Identity_Information (IRK)
- 0x09 Identity_Address_Information
- 0x0a Signing_Information (CSRK)
- 0x0b Security_Request
- 0x0c Pairing_Public_Key
- 0x0d Pairing_DHKey_Check

### 6. Отчёт

Сгенерируй markdown:

```
# btsnoop report

## Summary
- File: foo.snoop
- Records: 1234
- Connections: 2
- Total bytes: ...

## Connection 0x0040
... timeline ...

## Connection 0x0041
... timeline ...
```

## Критерии успеха

- Парсит реальный btsnoop (свой из project-02).
- Корректно реассемблирует фрагментированные ACL.
- GATT-discovery полностью разбирается на сервисы/характеристики.
- SMP-pairing визуализируется как stages.
- Прогон на сторонних btsnoop (например, Android `btsnoop_hci.log`) тоже работает.

## Расширения

- Поддержи decryption ACL пакетов, если LTK известен (требует AES-CCM реализации).
- Сгенерируй plantUML или mermaid sequence diagram из timeline.
- Web UI: HTML с раскрывающимися узлами.

## Ресурсы

- btsnoop spec: https://fte.com/.../BT_Snoop_File_Format.htm
- BlueZ `monitor/btsnoop.c`.
- Wireshark `epan/dissectors/packet-bthci_*.c` — образец дисектора.

# Проект 03 — Свой HCI-sniffer (parser над `btmon -w`)

## Цель

Написать парсер HCI пакетов: вход — byte stream, выход — структурированное описание (как у `btmon`, но _ваше_). Сначала на тестовых hex-строках, потом на live btsnoop файлах.

## Что вы изучите

- Точное двоичное представление каждого типа HCI-пакета.
- Семантику `Number_Of_Completed_Packets` и flow control.
- ACL fragmentation: PB Flag.
- Декодирование L2CAP заголовков (с CID-based dispatch).
- Декодирование ATT/SMP пакетов на верхнем уровне.

## Этапы

### 1. Минимальный command-decoder

```python
# python
OGF_TO_NAME = {
    0x01: "Link Control",
    0x02: "Link Policy",
    0x03: "Controller & Baseband",
    0x04: "Informational",
    0x05: "Status",
    0x06: "Testing",
    0x08: "LE",
    0x3F: "Vendor",
}

OCF_NAMES = {
    (0x03, 0x0003): "HCI_Reset",
    (0x03, 0x0013): "Write_Local_Name",
    (0x04, 0x0001): "Read_Local_Version_Information",
    (0x04, 0x0009): "Read_BD_ADDR",
    (0x08, 0x000b): "LE_Set_Scan_Parameters",
    (0x08, 0x000c): "LE_Set_Scan_Enable",
    (0x08, 0x000d): "LE_Create_Connection",
    # контроллер с extended advertising (Bluetooth 5) получает от ядра эти:
    (0x08, 0x0041): "LE_Set_Extended_Scan_Parameters",
    (0x08, 0x0042): "LE_Set_Extended_Scan_Enable",
    (0x08, 0x0043): "LE_Extended_Create_Connection",
    # ... добавь самые частые из cheatsheets/hci-commands.md
}

def decode_command(buf: bytes):
    assert buf[0] == 0x01  # H4 command
    opcode = buf[1] | (buf[2] << 8)
    ogf = opcode >> 10
    ocf = opcode & 0x3FF
    plen = buf[3]
    params = buf[4:4 + plen]
    return {
        "type": "command",
        "ogf": ogf, "ocf": ocf,
        "name": OCF_NAMES.get((ogf, ocf), f"Unknown ({ogf:#x}|{ocf:#x})"),
        "params": params.hex(),
    }
```

### 2. Event decoder

```python
EVENT_NAMES = {
    0x05: "Disconnection_Complete",
    0x0e: "Command_Complete",
    0x0f: "Command_Status",
    0x13: "Number_Of_Completed_Packets",
    0x3e: "LE_Meta",
    # ...
}

def decode_event(buf: bytes):
    assert buf[0] == 0x04  # H4 event
    code = buf[1]
    plen = buf[2]
    params = buf[3:3 + plen]
    out = {"type": "event", "code": code,
           "name": EVENT_NAMES.get(code, f"unknown 0x{code:02x}"),
           "params": params.hex()}
    if code == 0x3e:  # LE_Meta
        out["le_subevent"] = params[0]
    elif code == 0x0e:  # Command_Complete
        out["ncmd"] = params[0]
        out["opcode"] = params[1] | (params[2] << 8)
        if plen > 3:  # у NOP (opcode 0x0000) return parameters нет
            out["status"] = params[3]
    return out
```

### 3. ACL декодер

```python
def decode_acl(buf: bytes):
    # H4 type = 0x02 — ACL
    handle_flags = buf[1] | (buf[2] << 8)
    handle = handle_flags & 0x0FFF
    pb = (handle_flags >> 12) & 0x3
    bc = (handle_flags >> 14) & 0x3
    dlen = buf[3] | (buf[4] << 8)
    payload = buf[5:5+dlen]
    if pb == 0b01:  # продолжение: L2CAP-заголовка нет, нужна сборка (project-05)
        return {"type": "acl", "handle": handle, "pb": pb, "fragment": payload.hex()}
    # L2CAP внутри
    l2_len = payload[0] | (payload[1] << 8)
    cid = payload[2] | (payload[3] << 8)
    l2_payload = payload[4:4 + l2_len]
    return {"type": "acl", "handle": handle, "pb": pb,
            "cid": cid, "l2_payload": l2_payload.hex()}
```

CID семантика:
- 0x0001 — L2CAP signaling (BR/EDR).
- 0x0002 — Connectionless (BR/EDR).
- 0x0003 — AMP manager.
- 0x0004 — ATT (LE).
- 0x0005 — LE Signaling.
- 0x0006 — SMP (LE).
- 0x0007 — SMP (BR/EDR).
- ≥ 0x0040 — dynamic channels.

### 4. ATT декодер (для CID=0x0004)

```python
ATT_OPS = {
    0x01: "Error_Response",
    0x02: "Exchange_MTU_Request",
    0x03: "Exchange_MTU_Response",
    0x08: "Read_By_Type_Request",
    0x09: "Read_By_Type_Response",
    0x0A: "Read_Request",
    0x0B: "Read_Response",
    0x10: "Read_By_Group_Type_Request",
    0x11: "Read_By_Group_Type_Response",
    0x12: "Write_Request",
    0x13: "Write_Response",
    0x1B: "Handle_Value_Notification",
    0x1D: "Handle_Value_Indication",
    0x1E: "Handle_Value_Confirmation",
    0x52: "Write_Command",
}

def decode_att(payload: bytes):
    op = payload[0]
    return {"att_op": ATT_OPS.get(op, f"0x{op:02x}"), "payload": payload[1:].hex()}
```

### 5. Integration с btsnoop файлом

Используй `templates/btsnoop-parser.py` как стартер. Замени `print` на твой `decode_*`-pipeline. `decode_*` выше ждут H4-байт в начале, а в записи `btmon -w` его нет: тип пакета бери из opcode записи.

### 6. Тестовые данные

Сними `btmon -w` своей реальной сессии (например, pairing, scan). Прогоняй через свой декодер.

### 7. Сверка с btmon

Запусти оригинальный `btmon -r` на том же файле. Сравни вывод. Должны совпадать имена пакетов.

## Критерии успеха

- Парсер корректно идентифицирует ≥ 20 типов HCI commands и ≥ 10 events.
- Поддерживает ACL fragmentation (PB=0,1,2 flags).
- ATT-операции декодируются как minimum в строку с opcode-именем.
- Прогоняется на файле с >1000 пакетов без exceptions.

## Расширения

- Добавь SMP-декодер (CID=0x0006).
- Добавь декодер AVDTP (A2DP signaling, dynamic CID).
- Сделай `--filter` чтобы показывать только LE traffic.

## Ресурсы

- Core Spec Vol 4 Part E (HCI).
- Core Spec Vol 3 Part A (L2CAP).
- Core Spec Vol 3 Part F (ATT).
- `linux/include/net/bluetooth/hci.h`.
- BlueZ `monitor/` исходники — образцовый парсер.

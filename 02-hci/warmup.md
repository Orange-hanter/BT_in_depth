# Warmup — Модуль 02

## 1. HCI пакеты глазами

Запусти любую команду в bluetoothctl с `btmon` рядом. Возьми _один_ HCI command и _один_ event. На бумаге разбери побайтно:

Пример: `Reset` (OGF=0x03, OCF=0x0003).

```
01    — H4 type indicator: command
03 0C — opcode little-endian = 0x0c03 = (0x03<<10)|0x0003
00    — parameter length = 0
```

Event `Command_Complete`:
```
04    — H4 type: event
0E    — event code = 0x0E
04    — parameter length
01    — Num_HCI_Command_Packets
03 0C — opcode
00    — Status: Success
```

## 2. Прочти главные структуры в kernel

```bash
cd ~/src/linux
less include/net/bluetooth/hci.h         # все структуры command/event
less include/net/bluetooth/hci_core.h    # ядро структур connection
less net/bluetooth/hci_event.c | head -100
```

Особенно: `struct hci_command_hdr`, `struct hci_event_hdr`, `struct hci_acl_hdr`.

## 3. Заголовки для user-space

В UAPI ядра заголовков Bluetooth нет, userspace берёт их из `libbluetooth-dev`:

```bash
less /usr/include/bluetooth/hci.h
less /usr/include/bluetooth/bluetooth.h
```

Здесь определены сокет-семейство `AF_BLUETOOTH`, BTPROTO_* константы.

## 4. Поднять raw HCI socket из shell (одноразово, через python)

```python
# python -i
import socket
import struct

s = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_RAW, socket.BTPROTO_HCI)
s.bind((0,))                 # bind на hci0

# По умолчанию фильтр сокета пуст и recv() не вернёт ничего.
# struct hci_filter { u32 type_mask; u32 event_mask[2]; u16 opcode; }
flt = struct.pack("<IIIHxx", 1 << 0x04, 0xFFFFFFFF, 0xFFFFFFFF, 0)  # все HCI events
s.setsockopt(socket.SOL_HCI, socket.HCI_FILTER, flt)

# Read_Local_Name (OGF=0x03, OCF=0x0014) = opcode 0x0c14
cmd = bytes([0x01, 0x14, 0x0c, 0x00])
s.send(cmd)
data = s.recv(258)
print(data.hex())
# parse: 04 0E xx 01 14 0C status name(248 bytes)
```

(Может потребоваться `sudo` или `CAP_NET_RAW`.)

## 5. Тур по `hciconfig` (legacy, но обучает)

```bash
sudo hciconfig hci0 -a
sudo hciconfig hci0 features
sudo hciconfig hci0 lm
sudo hciconfig hci0 version
```

Эти команды — обёртки над HCI commands. `hciconfig version` = `Read_Local_Version_Information`.

## 6. `btmon` с timestamping

```bash
sudo btmon        # по умолчанию: секунды от начала записи
sudo btmon -t     # время суток
sudo btmon -T     # дата и время
```

Смещение от начала удобно для измерения задержек, абсолютное время — для сопоставления с `journalctl`.

## Готов?

Идём в [project-03-hci-sniffer.md](project-03-hci-sniffer.md).

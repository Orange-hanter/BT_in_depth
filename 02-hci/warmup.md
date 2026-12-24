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

## 3. UAPI для user-space

```bash
less include/uapi/linux/hci.h     # копия для userspace
less include/uapi/linux/bluetooth.h
```

Здесь определены сокет-семейство `AF_BLUETOOTH`, BTPROTO_* константы.

## 4. Поднять raw HCI socket из shell (одноразово, через python)

```python
# python -i
import socket
import struct

s = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_RAW, socket.BTPROTO_HCI)
s.bind((0,))                 # bind на hci0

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
sudo hciconfig hci0 ver
```

Эти команды — обёртки над HCI commands. `hciconfig version` = `Read_Local_Version_Information`.

## 6. `btmon` с timestamping

```bash
sudo btmon -tT
```

`T` показывает время с момента сессии. Полезно для debugging timing'а.

## Готов?

Идём в [project-03-hci-sniffer.md](project-03-hci-sniffer.md).

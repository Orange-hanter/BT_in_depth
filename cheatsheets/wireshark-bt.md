# Wireshark для Bluetooth

`btmon` хорош для realtime CLI, Wireshark — для глубокого разбора с фильтрами и dissector'ами.

## Открытие btsnoop

```bash
wireshark /tmp/session.snoop
# или live
sudo wireshark -k -i bluetooth-monitor
```

`bluetooth-monitor` интерфейс автоматически появляется, если есть `bluez-libs` и `setcap` на `dumpcap`.

## Главные dissector'ы

Wireshark парсит:
- HCI commands/events.
- L2CAP с CID-based dispatching.
- ATT (LE).
- SMP (LE pairing).
- SDP (BR/EDR).
- RFCOMM.
- AVDTP, AVCTP (audio).
- HFP/HSP (AT commands в RFCOMM).
- HID over Bluetooth (BR/EDR HID).
- OBEX.

## Полезные фильтры

```
# только LE traffic
bthci_evt.le_meta_subevent || bthci_cmd.ogf == 0x08

# конкретный adapter
bluetooth.src == aa:bb:cc:dd:ee:ff

# pairing-related events
bthci_evt.event == 0x08              # Encryption Change
btsmp                                  # SMP traffic

# GATT operations
btatt.opcode == 0x0a                   # Read Request
btatt.opcode == 0x12                   # Write Request
btatt.opcode == 0x1d                   # Handle Value Notification
btatt                                  # любой ATT

# scan / advertising
bthci_evt.le_meta_subevent == 0x02     # advertising reports
bthci_cmd.opcode == 0x200b             # LE_Set_Scan_Parameters

# конкретное устройство
btle.master_bd_addr == aa:bb:cc:dd:ee:ff || btle.slave_bd_addr == aa:bb:cc:dd:ee:ff
```

## Decryption LE-трафика

Если есть LTK (из bonding, или sniffed first connection):
- Edit → Preferences → Protocols → BT SMP → «Encryption Key List».
- Введи master/slave BD_ADDR + LTK + EDIV + Rand.
- Wireshark расшифрует зашифрованные ACL пакеты.

Для пассивного sniffer'а (nRF, Ubertooth) decryption обычно невозможен без compromised pairing.

## Statistics

`Statistics → Bluetooth → Devices` — все BD_ADDR, что встречались в файле, с counter'ами.

`Statistics → Bluetooth → ATT Server Attributes` — таблица атрибутов GATT.

## I/O Graph

`Statistics → I/O Graph` — графики количества пакетов/времени. Полезно для оценки роста connection interval.

## Trace-recipes

### Анализ pairing

1. Открой btsnoop, filter `btsmp`.
2. Найди:
   - SMP Pairing Request (opcode 0x01) — с обозначением IO capabilities, OOB, AuthReq.
   - SMP Pairing Response — ответ peer'а.
   - SMP Pairing Confirm — exchange.
   - SMP Pairing Random — exchange.
   - SMP Pairing Public Key (если LE SC).
   - SMP Pairing DHKey Check.
3. Сравни IO capabilities со спекой 3.5.2, чтобы понять, какой метод pairing выбран.

### Анализ scan-discovery

1. Filter `bthci_evt.le_meta_subevent == 0x02`.
2. Каждый row — Advertising Report.
3. Expand `Advertising Data` — раскрытие AD-types.

### Анализ A2DP качества

1. Filter `btavdtp`.
2. Найди `AVDTP Configure Capabilities` — какой codec и параметры.
3. Find `btavdtp.signaling.signal_id == 0x06` — Start Stream.
4. Стрим аудио — в L2CAP-канал.

## Сравнение с btmon

| Задача                              | Лучше              |
| ----------------------------------- | ------------------ |
| Realtime debug «прямо сейчас»       | btmon              |
| Глубокий postmortem-анализ          | Wireshark          |
| Фильтрация по сложным условиям      | Wireshark          |
| Vendor-specific decoding            | btmon (с `-J`)     |
| Decryption LE                       | Wireshark          |
| Скриптовая обработка                | свой парсер btsnoop|
| Share с командой                    | btsnoop + Wireshark|

## Альтернатива: `tshark`

```bash
sudo tshark -i bluetooth-monitor -Y "btatt.opcode == 0x12" -T fields -e btatt.handle -e btatt.value
sudo tshark -r session.snoop -Y "btsmp"
```

Полезно для batch-обработки в CI или больших dumps.

## Полезно знать

- Wireshark _не_ сможет показать RF-уровень (channel hopping, PHY). Для этого нужен external sniffer + специальный capture format.
- HCI-уровень в btsnoop — это «гидро-уровень»: видно команды, но не RF-эфир.
- Capture file (.snoop, .btsnoop, .pcap) — общий формат, переносится между tools.

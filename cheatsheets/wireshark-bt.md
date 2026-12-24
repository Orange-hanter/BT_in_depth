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
bthci_evt.le_meta_subevent || bthci_cmd.opcode.ogf == 0x08

# конкретный adapter
bluetooth.src == aa:bb:cc:dd:ee:ff

# pairing-related events
bthci_evt.code == 0x08              # Encryption Change
btsmp                                  # SMP traffic

# GATT operations
btatt.opcode == 0x0a                   # Read Request
btatt.opcode == 0x12                   # Write Request
btatt.opcode == 0x1b                   # Handle Value Notification
btatt.opcode == 0x1d                   # Handle Value Indication
btatt                                  # любой ATT

# scan / advertising
bthci_evt.le_meta_subevent == 0x02     # advertising reports
bthci_cmd.opcode == 0x200b             # LE_Set_Scan_Parameters

# конкретное устройство в захвате из эфира (в Wireshark до 4.x: master/slave)
btle.central_bd_addr == aa:bb:cc:dd:ee:ff || btle.peripheral_bd_addr == aa:bb:cc:dd:ee:ff
```

## Decryption LE-трафика

Различай два вида захвата:

- **btsnoop с хоста** (`btmon`, Android). Шифрование делает контроллер, на HCI трафик открытый. Расшифровывать нечего.
- **Эфир** (nRF Sniffer, Sniffle, Ubertooth). После `LL_START_ENC_REQ` payload зашифрован AES-CCM. Чтобы его прочитать, нужен LTK _и_ записанный старт шифрования: из `LL_ENC_REQ`/`LL_ENC_RSP` берутся SKD и IV, из них и LTK выводится session key.

В самом Wireshark поля для LTK нет. Рабочие способы:

- nRF Sniffer: LTK вводится в панели инструментов плагина до установки соединения, расшифровывает прошивка sniffer'а.
- [crackle](https://github.com/mikeryan/crackle) по готовому pcap: `crackle -i in.pcap -o out.pcap -l <LTK>`. Для LE Legacy с Just Works или Passkey crackle подбирает TK сам, если записан pairing. Для LE Secure Connections подбор невозможен (ECDH).

## Statistics

`Wireless → Bluetooth Devices` — все BD_ADDR, что встречались в файле, с counter'ами.

`Wireless → Bluetooth ATT Server Attributes` — таблица атрибутов GATT.

## I/O Graph

`Statistics → I/O Graph` — графики количества пакетов/времени. Помогает увидеть паузы и всплески трафика.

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
3. Сравни IO capabilities со спекой (Vol 3 Part H, 2.3.5.1), чтобы понять, какой метод pairing выбран.

### Анализ scan-discovery

1. Filter `bthci_evt.le_meta_subevent == 0x02`.
2. Каждый row — Advertising Report.
3. Expand `Advertising Data` — раскрытие AD-types.

### Анализ A2DP качества

1. Filter `btavdtp`.
2. Найди `Set Configuration` (`btavdtp.signal_id == 0x03`) — какой codec и параметры.
3. Найди Start (`btavdtp.signal_id == 0x07`).
4. Стрим аудио — в L2CAP-канал.

## Сравнение с btmon

| Задача                              | Лучше              |
| ----------------------------------- | ------------------ |
| Realtime debug «прямо сейчас»       | btmon              |
| Глубокий postmortem-анализ          | Wireshark          |
| Фильтрация по сложным условиям      | Wireshark          |
| Vendor-specific decoding            | btmon              |
| Захват из эфира (LL)                | Wireshark          |
| Скриптовая обработка                | свой парсер btsnoop|
| Share с командой                    | btsnoop + Wireshark|

## Альтернатива: `tshark`

```bash
sudo tshark -i bluetooth-monitor -Y "btatt.opcode == 0x12" -T fields -e btatt.handle -e btatt.value
sudo tshark -r session.snoop -Y "btsmp"
```

Полезно для batch-обработки в CI или больших dumps.

## Полезно знать

- Из btsnoop нельзя узнать RF-уровень (channel hopping, PHY). Для этого нужен внешний sniffer, его pcap Wireshark открывает.
- HCI-уровень в btsnoop — видны команды, события и данные между хостом и контроллером, но не эфир.
- Capture file (.snoop, .btsnoop, .pcap) — общий формат, переносится между tools.

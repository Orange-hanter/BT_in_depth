# btmon cheatsheet

`btmon` — современный sniffer всего, что течёт через HCI и mgmt. Заменяет древний `hcidump`.

## Запуск

```bash
sudo btmon                                # online live
sudo btmon -w session.snoop               # writing pcap-like (btsnoop format)
sudo btmon -r session.snoop               # replay
sudo btmon -i hci0                        # фильтр по контроллеру
sudo btmon -t                             # абсолютные timestamps
sudo btmon -T                             # tail-style timestamps
sudo btmon -A                             # decode A2DP RTP payload
sudo btmon -E ttyUSB0                     # transport-level (UART)
sudo btmon -J intel,hci0                  # vendor decoder for Intel
sudo btmon -d hcidump                     # use hcidump-compatible format
```

## Что показывает

- Все HCI commands (host → controller).
- Все HCI events (controller → host).
- ACL data (с decode по протоколу: L2CAP, ATT, SMP, SDP, RFCOMM).
- mgmt-events и -commands.
- SCO data (audio).
- New: ISO data (LE Audio).

## Чтение вывода

Каждая запись:

```
< HCI Command: LE Set Scan Parameters (0x08|0x000b) plen 7   # < = от хоста
        Type: Active (0x01)
        Interval: 60.000 msec (0x0060)
        ...
> HCI Event: Command Complete (0x0e) plen 4                  # > = от контроллера
        LE Set Scan Parameters (0x08|0x000b) ncmd 1
        Status: Success (0x00)
```

`<` и `>` — направление. `<` host→controller, `>` controller→host. `! ` — vendor/special.

`(0x08|0x000b)`: первая = OGF (Opcode Group Field), вторая = OCF (Opcode Command Field). Вместе формируют opcode.

## Главные категории команд

```
0x01  Link Control            HCI_Inquiry, Create_Connection, ...
0x02  Link Policy             Set_Sniff_Mode, ...
0x03  Controller & Baseband   Reset, Set_Event_Mask, Read_Local_Name
0x04  Informational           Read_Local_Version, Read_BD_ADDR
0x05  Status                  Read_RSSI
0x06  Testing                 — редко используется
0x08  LE Controller           Все LE_*
0x3F  Vendor-specific
```

## Главные категории events

- `0x05` Disconnection Complete
- `0x06` Authentication Complete
- `0x08` Encryption Change
- `0x0e` Command Complete
- `0x0f` Command Status
- `0x13` Number Of Completed Packets
- `0x3e` LE Meta Event (внутри — subevents):
  - `0x01` Connection Complete
  - `0x02` Advertising Report
  - `0x05` Long Term Key Request
  - `0x0a` Enhanced Connection Complete
  - `0x0d` Channel Selection Algorithm

## Полезные приёмы

### 1. Сессия pairing

```bash
sudo btmon -w pair.snoop &
bluetoothctl pair AA:BB:CC:DD:EE:FF
# Ctrl-C
btmon -r pair.snoop | less
```

В выводе найди:
- `Create Connection` или `LE Create Connection`.
- `Authentication Requested` / `LE Long Term Key Request`.
- `IO Capability Request/Reply`.
- `User Confirmation Request` / Passkey-events.
- `Encryption Change` Status: Success.

### 2. Декодирование GATT

`btmon` парсит ATT-уровень:

```
> ACL Data RX: ...
      ATT: Read By Type Request (0x08)
        Handle range: 0x0001-0xffff
        Attribute type: Primary Service (0x2800)
```

Можешь следить за GATT-discovery точно по справочнику.

### 3. Vendor-specific commands

```
< HCI Command: Vendor (0x3f|0x0029) plen ...
```

Без декодера — hex-dump. С `-J intel,hci0` — расшифрует Intel-vendor opcode.

### 4. Audio payload

С флагом `-A` `btmon` декодирует A2DP RTP. Можно увидеть SBC/AAC frame'ы.

## btsnoop файл

`-w` пишет в btsnoop-формате (Bluetooth standardized snoop). Совместим с:
- Wireshark (открывает напрямую).
- Самописными парсерами (проект 05 курса).
- Android `btsnoop_hci.log`.

Формат: header «btsnoop\0» + 4-byte version + 4-byte datalink-type + записи. Каждая запись: 24-byte header + payload.

## Полезные one-liner'ы

```bash
# что прислал контроллер за последние 5 сек
sudo btmon -T 2>&1 | head -200

# online + запись одновременно
sudo btmon -w session.snoop --tee

# мониторинг конкретного устройства (по адресу — фильтр глазами)
sudo btmon | grep -A 5 "AA:BB:CC:DD:EE:FF"

# replay чужого btsnoop из Android
sudo btmon -r ~/Downloads/btsnoop_hci.log
```

## Когда btmon недостаточно

- Нужен RF-уровень — не покажет, ему нужен external sniffer (Ubertooth, nRF Sniffer).
- Encrypted ACL — если ключи не известны, payload зашифрован. (Wireshark может decrypt при наличии LTK.)
- Пакеты до initial HCI Reset — не видны (btmon стартует после).

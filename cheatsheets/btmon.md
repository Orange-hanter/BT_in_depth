# btmon cheatsheet

`btmon` — современный sniffer всего, что течёт через HCI и mgmt. Заменяет древний `hcidump`.

## Запуск

```bash
sudo btmon                                # online live
sudo btmon -w session.snoop               # вывод на экран + запись в btsnoop
sudo btmon -r session.snoop               # replay
sudo btmon -i hci0                        # фильтр по контроллеру
sudo btmon -t                             # время суток вместо смещения от начала
sudo btmon -T                             # дата и время
sudo btmon -S                             # показывать SCO-трафик
sudo btmon -A                             # показывать поток A2DP
sudo btmon -I                             # показывать ISO-трафик (LE Audio)
sudo btmon -M                             # mgmt-трафик
sudo btmon -d /dev/ttyUSB0 -B 1000000     # читать monitor-протокол с TTY (Zephyr и т.п.)
btmon -a session.snoop                    # статистика по записанному файлу
```

## Что показывает

- Все HCI commands (host → controller).
- Все HCI events (controller → host).
- ACL data (с decode по протоколу: L2CAP, ATT, SMP, SDP, RFCOMM).
- mgmt-events и -commands.
- SCO data (с `-S`).
- ISO data, LE Audio (с `-I`).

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

`<` и `>` — направление. `<` host→controller, `>` controller→host. `=` — служебные записи (появление адаптера, версии), `@` — mgmt.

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
  - `0x0d` Extended Advertising Report
  - `0x14` Channel Selection Algorithm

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
      ATT: Read By Group Type Request (0x10) len 6
        Handle range: 0x0001-0xffff
        Attribute group type: Primary Service (0x2800)
```

Можешь следить за GATT-discovery точно по справочнику.

### 3. Vendor-specific commands

```
< HCI Command: Vendor (0x3f|0x0029) plen ...
```

Декодер вендора `btmon` выбирает сам по manufacturer ID контроллера (в `monitor/` есть `intel.c`, `broadcom.c`, `msft.c`). Для старой записи без этой информации задай ID вручную: `btmon -V 2 -r file.snoop` (2 = Intel). Неизвестные команды выводятся как hex-dump.

### 4. Audio payload

С флагом `-A` `btmon` показывает поток A2DP: заголовки RTP и параметры SBC-кадров.

## btsnoop файл

`-w` пишет в btsnoop с datalink-type 2001 (Linux Monitor): в поле flags лежат индекс адаптера и opcode записи, кроме HCI сохраняются mgmt и служебные события. Файл открывают:
- Wireshark (открывает напрямую).
- Самописными парсерами (проект 05 курса).

Обратное тоже работает: `btmon -r` читает Android `btsnoop_hci.log` (datalink-type 1002).

Формат: header «btsnoop\0» + 4-byte version + 4-byte datalink-type + записи. Каждая запись: 24-byte header + payload.

## Полезные one-liner'ы

```bash
# записать ровно 5 секунд
sudo timeout 5 btmon -w session.snoop

# мониторинг конкретного устройства (по адресу — фильтр глазами)
sudo btmon | grep -A 5 "AA:BB:CC:DD:EE:FF"

# replay чужого btsnoop из Android
btmon -r ~/Downloads/btsnoop_hci.log
```

## Когда btmon недостаточно

- Нужен RF-уровень — не покажет, ему нужен external sniffer (Ubertooth, nRF Sniffer).
- Нужно видеть, что реально ушло в эфир: шифрование, retransmission, hop sequence. Шифрует и расшифровывает контроллер, поэтому на HCI payload ACL всегда открытый — ключи для чтения `btmon`-лога не нужны.
- Инициализация контроллера видна, только если `btmon` запущен до загрузки драйвера.

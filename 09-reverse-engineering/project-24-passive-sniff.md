# Проект 24 — Пассивный sniffing с nRF52 / Ubertooth

## Цель

Захватить трафик между двумя BT-устройствами, не участвуя в коммуникации. Это даёт «третье око» в дополнение к `btmon` (который видит только одну сторону).

## Что вы изучите

- LE радио на уровне канала: 3 advertising-канала (37, 38, 39) + 37 data-каналов (0–36), frequency hopping.
- Захват advertisement: легко (только 3 канала).
- Захват connection: сложнее — нужно вычислить hop pattern.
- Encrypted vs plain: pre-shared LTK или MITM на pair.
- Limits пассивного RE: encrypted traffic = «непрозрачный».

## Этапы

### 1. Подготовить sniffer

Два варианта: nRF52840 Dongle с Nordic nRF Sniffer (захват идёт из Wireshark, через extcap) или донгл на TI CC2652P/CC1352 с Sniffle. Дальше — команды для Sniffle:

```bash
git clone https://github.com/nccgroup/Sniffle
cd Sniffle/python_cli
pip install -r requirements.txt
```

Подключи dongle, проверь:

```bash
./sniff_receiver.py --help
```

### 2. Захват advertising

```bash
./sniff_receiver.py -o /tmp/adv.pcap
# в Wireshark или tshark:
tshark -r /tmp/adv.pcap -Y "btle.advertising_header.pdu_type"
```

Найди _свой_ BLE-таг или phone. Запиши его BD_ADDR и AD-content.

### 3. Захват connection (LE)

При connection request peer'ы переходят на data channels (0–36). Нужно следовать за hop sequence.

```bash
./sniff_receiver.py -m AA:BB:CC:DD:EE:FF -o /tmp/conn.pcap
```

`-m` — адрес advertiser'а (peripheral). Sniffer дождётся `CONNECT_IND` к нему и пойдёт за соединением. Если адрес меняется (RPA), вместо `-m` задай IRK через `-i`.

Захват ATT-трафика на data channels — увидишь reads/writes/notifications.

### 4. Анализ в Wireshark

`Wireless → Bluetooth ATT Server Attributes` — таблица handles/UUIDs/values.

### 5. Decryption

Если сессия зашифрована (после pair), пакеты будут payload-encrypted.

Опции:
- **Записать сам pairing** — если sniffer был активен с момента первого pair (LE Legacy), можно вычислить TK/STK/LTK. В LE Secure Connections — нельзя (ECDH защищает).
- **Известный LTK** — LTK лежит на Linux-хосте в `/var/lib/bluetooth/<adapter>/<device>/info`. Запиши начало зашифрованного соединения (нужны `LL_ENC_REQ`/`LL_ENC_RSP`) и расшифруй: `crackle -i conn.pcap -o plain.pcap -l <LTK>`.
- **Нет ничего** — encrypted данные останутся непрозрачными.

В nRF Sniffer LTK вводится в панели плагина до соединения. Подробнее — [cheatsheets/wireshark-bt.md](../cheatsheets/wireshark-bt.md).

### 6. Эксперимент

Возьми _своё_ устройство (например, BLE-таг). Делай:

1. Включи sniffer.
2. Удали bond на host'е (`bluetoothctl remove`).
3. Pair снова — sniffer запишет SMP exchange.
4. После pair — обычное использование.

Можешь увидеть всё, что устройство шлёт.

### 7. BR/EDR

Для BR/EDR пассивный sniffing сложнее (frequency hopping 1600 раз/сек по 79 каналам). Ubertooth поддерживает, но deciphering — почти не работает без known link key.

### 8. Документирование

Создай `vendor-protocol-notes.md` для конкретного устройства:

```markdown
## Device: <name>, FW vN.N
### Advertising
- Local Name: ...
- Service UUIDs: ...
- Manufacturer Data: 0xFFFF [hex] = "..."

### Services
- 0x180F Battery: standard
- 0xFEED Custom: ...

### Communication patterns
- On connect, host writes 0x01 to 0xFEED01 → device responds with config.
- Notifications on 0xFEED02 every 1s, payload format = ...
```

Это твой growing справочник.

## Критерии успеха

- Захвачен и проанализирован полный pairing trail хотя бы одного своего устройства.
- Захват расшифрован с известным LTK и открыт в Wireshark.
- Документирован вендорский protocol для одного устройства.

## Расширения

- Установи второй sniffer и сравни в реальном времени два adapter'а одного chipset'а.
- Захвати communication между phone'ом и наушниками для разбора A2DP / aptX сигналинга.
- Auracast (LE Audio broadcast): sniff streams.

## Ресурсы

- Sniffle docs.
- Nordic nRF Sniffer user guide.
- Mike Ryan paper (USENIX).
- Pieter Robyns talks (Bluetooth security).

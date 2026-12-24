# Проект 16 — Отладка реальной BT-клавиатуры/мыши

## Цель

Взять _свою_ конкретную BT-клавиатуру (или мышь). Полностью разобрать её работу:
- Какой профиль (BR/EDR HID vs HOGP)?
- Какой Report Descriptor?
- Какая end-to-end latency?
- Где у неё боли (если есть)?

Это самый ценный проект курса — он напрямую решает реальную проблему.

## Что вы изучите

- Различать HID Profile (BR/EDR) и HOGP (LE) по сигнатурам в `bluetoothctl info`.
- Найти hidraw устройство, ассоциированное с BT.
- Замерять «нажатие → событие на хосте» latency.
- Анализировать паттерн «отвалов» по `btmon`.
- Корректировать через настройки kernel-input, sniff mode (BR/EDR), connection parameters (LE).

## Этапы

### 1. Идентификация

```bash
# подключи устройство
bluetoothctl info AA:BB:..
# смотри UUIDs — 0x1124 (Human Interface Device) для BR/EDR, 0x1812 для HOGP.
ls -l /sys/class/bluetooth/hci0/AA:BB:CC:DD:EE:FF/   # если есть
```

### 2. Найти hidraw / event

```bash
cat /proc/bus/input/devices | grep -A 5 "Bluetooth"
```

Запиши `eventN` и `hidrawN`.

### 3. Report Descriptor

```bash
sudo cat /sys/class/hidraw/hidrawN/device/report_descriptor | hidrd-convert -o spec
```

Разбери: какие usage pages, какие reports, какой размер каждого.

### 4. Raw events

```bash
sudo hexdump -C /dev/hidrawN
# нажми клавишу — увидишь raw report
```

Сопоставь байты с Report Descriptor: какие bit'ы за какие клавиши?

### 5. Latency измерение

Самый простой способ: установить high-precision timestamp на keystroke и сравнить со временем «нажатия».

Поставь camera/phone-camera для записи нажатия + screen. Прокручивай покадрово. Latency обычно 8–30 мс на BR/EDR, 30–80 мс на LE (зависит от connection interval).

Или: для повторяющихся событий — снимай `btmon` + `evtest` с timestamps, корреллируй.

### 6. `btmon` во время использования

```bash
sudo btmon -w kbd.snoop
# поработай 30 сек на клавиатуре, потом подожди idle, потом снова поработай
sudo kill ...
```

Анализ:
- BR/EDR HID: HID-data на L2CAP Interrupt channel (PSM 0x0013). Каждый keystroke = ACL packet.
- HOGP: GATT Notifications на HID Report characteristic.
- Между нажатиями — на BR/EDR обычно sniff mode (low-power, periodic poll). На LE — connection interval (например, 7.5–30 мс).

### 7. Проблема «отвал после idle»

Если у тебя проблема — снимай лог в момент проблемы. Что видно:
- `Disconnection_Complete` reason = 0x08 (Supervision Timeout)? — Связь молчала дольше LSTO.
- Reason = 0x13 (Remote User Terminated)? — Устройство ушло в deep sleep.
- Reason = 0x16 (Connection Terminated by Local Host)? — Linux что-то решил.

### 8. Сравни с другим хостом

Если есть Windows/Android — подключи туда же. Замерь latency, проверь отвал.

Если на Windows работает, на Linux — нет, проблема в Linux-side. Если везде badly — проблема в device.

### 9. Customize: sniff mode (BR/EDR)

```bash
sudo hcitool lp AA:BB:..      # link policy
cat /sys/kernel/debug/bluetooth/hci0/sniff_min_interval   # в слотах по 0.625 мс
cat /sys/kernel/debug/bluetooth/hci0/sniff_max_interval
```

Остальные параметры контроллера:
```bash
sudo ls /sys/kernel/debug/bluetooth/hci0/
```

### 10. Customize: connection parameters (LE)

Для LE можно попросить со стороны устройства обновить параметры связи через L2CAP Connection Parameter Update Request (CID 0x0005). На уровне Linux значения по умолчанию для новых соединений лежат в debugfs, по файлу на параметр:
```bash
cd /sys/kernel/debug/bluetooth/hci0/      # нужен root
cat conn_min_interval conn_max_interval   # единица — 1.25 мс
cat conn_latency supervision_timeout      # события; единица — 10 мс
echo 6 | sudo tee conn_min_interval       # 7.5 мс, затем переподключи устройство
```
Те же значения постоянно задаются в `/etc/bluetooth/main.conf`, секция `[LE]`.

## Критерии успеха

- Знаешь профиль свой клавиатуры/мыши.
- Можешь декодировать любой HID report по байтам.
- Замерил latency (хотя бы примерно).
- Если есть проблема — нашёл root cause или хотя бы сформулировал проверяемую гипотезу.
- Документировал всё в `lab-notes/<device-name>.md`.

## Расширения

- Запиши Report Descriptor чужого устройства и перенеси в свой uhid-эмулятор (project-15). Воспроизведи поведение.
- Поэкспериментируй с энергорежимами: смотри, как меняется latency при разных sniff/conn-interval.
- Если проблема repeatable — submit `linux-bluetooth` mailing list с `btmon`-логом.

## Ресурсы

- HID Profile spec.
- HOGP spec.
- `Documentation/hid/hid-bpf.rst` — современный BPF-based HID quirk fixing.
- `bluez/profiles/input/`.
- linux-bluetooth mailing list архив — много багов задокументированы.

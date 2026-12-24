# Проект 01 — Stack Tour: от антенны до D-Bus

## Цель

Понять _всё_, что происходит при простом действии: «подключить BT-наушники и проиграть звук». Не реализовать — _объяснить_ каждый шаг с точностью до подсистемы.

## Что вы изучите

- Все уровни стека: radio → LMP/LL → HCI → ACL/SCO/ISO → L2CAP → профили → bluetoothd → applications.
- Где живёт каждый уровень (firmware vs kernel vs userland).
- Какие интерфейсы между уровнями есть (HCI ABI, sockets API, D-Bus API).
- Семантику обнаружения (Inquiry/Page для BR/EDR vs Advertise/Scan для LE).

## Этапы

### 1. Картирование уровней

Создай `stack-map.md` со следующей таблицей. Заполни её сам, опираясь на спеку и `linux/Documentation/bluetooth/`:

```
| Уровень    | Где живёт                  | Главные ответственности      | Linux-компонент |
| ---------- | -------------------------- | ----------------------------- | --------------- |
| PHY        | controller chip            | radio: 2.4 GHz, GFSK         | (closed)        |
| Baseband   | controller chip            | timing, encoding, frequency hopping | (closed)|
| LM (BR/EDR)| controller chip            | LMP, paging, sniff, security | (closed)        |
| LL (LE)    | controller chip            | advertising, scanning, conn  | (closed)        |
| HCI        | граница host-controller    | commands/events ABI          | hci_*           |
| ACL/SCO/ISO| HCI transport             | data flows                   | hci_core.c      |
| L2CAP      | kernel                     | channels, fragmentation      | l2cap_core.c    |
| ATT        | kernel + userland          | attribute read/write         | gatt.c (BlueZ)  |
| GATT       | userland (bluetoothd)      | service/characteristic       | bluetoothd      |
| SDP        | userland (bluetoothd)      | service discovery (BR/EDR)   | bluetoothd      |
| SMP        | kernel                     | LE pairing                   | smp.c           |
| profile A2DP| userland (bluetoothd, PW) | audio transport over L2CAP   | profiles/audio  |
| profile HFP | userland (bluetoothd, PW)  | voice channel                | profiles/audio  |
| profile HID | kernel hidp + userland     | HID over BT                  | net/bluetooth/hidp |
| applications| your app                  | UI, business logic           | your code       |
```

### 2. Сценарий «подключить наушники»

Опиши пошагово, что происходит при `bluetoothctl connect AA:BB:CC:DD:EE:FF`:

1. CLI шлёт `Device1.Connect()` на D-Bus.
2. `bluetoothd` решает, какой профиль подключать (auto). Скажем, A2DP.
3. `bluetoothd` шлёт HCI Command `Create_Connection` (BR/EDR) или `LE_Create_Connection` (LE) через mgmt-сокет в ядро.
4. Ядро шлёт HCI command в controller через `btusb`.
5. Controller выполняет page (BR/EDR) или connect (LE).
6. На завершении controller шлёт `Connection_Complete` event.
7. Ядро посылает соответствующий mgmt-event в bluetoothd.
8. `bluetoothd` начинает SDP-запрос для discovery сервисов A2DP.
9. Открывает L2CAP-канал на AVDTP PSM (0x0019).
10. Обменивается AVDTP-сигналингом: capabilities, codec, start.
11. После start — PCM поток данных от приложения → SBC encoder (или AAC/aptX/LDAC) → L2CAP → ACL → controller → радио → наушники.

Опиши это в `connect-flow.md`. Подкрепи скриншотами `btmon`-логов.

### 3. Сценарий «нажать клавишу на BT-клавиатуре»

То же самое для BT-клавиатуры:

1. Клавиатура отправляет HID Report через свой L2CAP/HID Interrupt-канал (BR/EDR) или GATT HID Service notification (LE / HOGP).
2. Controller получает ACL, прокидывает в host через HCI.
3. Kernel `hidp` (BR/EDR) или generic GATT handler (LE) парсит HID report.
4. Report декодируется через HID report descriptor (полученный ранее во время `connect`).
5. События в `input subsystem` (`/dev/input/eventN`).
6. `libinput` / X / Wayland подбирает.
7. Приложение получает keystroke.

### 4. Сравни BR/EDR и LE

Таблицу из 8–10 строк: BR/EDR vs LE по аспектам:
- Радио (channels, modulation, hopping).
- Power.
- Throughput.
- Latency.
- Pairing.
- Discovery.
- Profiles.
- Топология (point-to-point vs star).

### 5. Bonus: путь kernel-модуля

```bash
modinfo btusb
modinfo bluetooth
modinfo hidp
modinfo rfcomm
modinfo bnep
modinfo cmtp
```

Объясни, какой за что отвечает.

## Критерии успеха

- `stack-map.md`, `connect-flow.md`, `keystroke-flow.md` написаны и проверены.
- Можешь пересказать любой пункт без подсматривания.
- Когда смотришь `btmon`-лог, понимаешь, какой уровень _говорит_ в каждой строке.

## Ресурсы

- Core Spec Vol 1 Part A.
- `Documentation/bluetooth/` в kernel sources.
- BlueZ `doc/`.
- Презентации Marcel Holtmann «BlueZ Architecture».

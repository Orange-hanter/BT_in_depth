# Проект 02 — Анатомия pairing'а: BR/EDR и LE

## Цель

Запустить pairing с двумя разными устройствами (одно BR/EDR — например, мышь, одно LE — например, BLE-таг), снять `btmon`-логи, и для каждого пакета объяснить роль, со ссылкой на главу спеки.

## Что вы изучите

- BR/EDR Secure Simple Pairing (SSP): IO capabilities matrix, методы (Just Works / Passkey / Numeric Comparison / OOB).
- LE Legacy Pairing vs LE Secure Connections.
- Роль Security Manager (SMP) в LE.
- Хранилище ключей: `/var/lib/bluetooth/<adapter>/<device>/`.
- IO Capabilities взаимодействие host ↔ controller через mgmt API.

## Окружение

- Минимум одно BR/EDR устройство (классическая мышь, наушники).
- Минимум одно LE устройство (BLE-таг, smart watch).

## Этапы

### 1. BR/EDR pairing

```bash
sudo btmon -w pair-bredr.snoop &
bluetoothctl
> agent KeyboardDisplay
> default-agent
> scan on
# ждём появления устройства
> scan off
> pair AA:BB:CC:DD:EE:FF
# отвечаем на запрос pin/numeric
> quit
sudo kill %1
```

Открой `pair-bredr.snoop` в Wireshark или `btmon -r`. Найди:

1. **Inquiry / Inquiry Result** — discovery.
2. **Create_Connection** — установление ACL.
3. **Connection_Complete**.
4. **Authentication_Requested** (или auto).
5. **IO_Capability_Request** / **Reply** — обмен capabilities.
6. **User_Confirmation_Request** или **User_Passkey_Request** — UX.
7. **Simple_Pairing_Complete**.
8. **Link_Key_Notification** — выработанный ключ хранится host'ом.
9. **Encryption_Change** Status: Success.

Для каждого — открой Core Spec Volume 4 Part E, найди раздел с подробным описанием полей, и впиши в `pair-bredr.md` структуру каждого пакета.

### 2. LE pairing

```bash
sudo btmon -w pair-le.snoop &
bluetoothctl
> scan le
# найди LE-устройство
> scan off
> pair AA:BB:CC:DD:EE:FF
> quit
sudo kill %1
```

В лог найди:

1. **LE_Advertising_Report** — устройство advertised.
2. **LE_Create_Connection** / **LE_Enhanced_Create_Connection**.
3. **LE_Connection_Complete** — handle, parameters.
4. **SMP Pairing_Request** (на L2CAP CID 0x0006 — SMP).
5. **SMP Pairing_Response**.
6. Если LE SC: **SMP Pairing_Public_Key** exchange (ECDH).
7. **SMP Pairing_Confirm**, **SMP Pairing_Random**.
8. **SMP Pairing_DHKey_Check** (LE SC).
9. **LE_Long_Term_Key_Request** event → **LE_Long_Term_Key_Request_Reply** command.
10. **Encryption_Change** Status: Success.
11. **SMP Identity_Information**, **SMP Signing_Information** (key distribution).

Опиши в `pair-le.md`. Подкрепи ссылками на Core Spec Vol 3 Part H (SMP).

### 3. Анализ IO capabilities

Поэкспериментируй с разными агентами:

```bash
bluetoothctl
> agent NoInputNoOutput
> pair AA:BB:..
# повтори с
> agent DisplayYesNo
> pair AA:BB:..
```

Сравни `btmon`-логи: в `IO_Capability_Request_Reply` поле IO Cap меняется, и выбранный метод pairing'а — другой.

Заполни матрицу:

|                 | NoInputNoOutput | DisplayOnly | DisplayYesNo | KeyboardOnly | KeyboardDisplay |
| --------------- | --------------- | ----------- | ------------ | ------------ | --------------- |
| NoInputNoOutput | Just Works      | Just Works  | Just Works   | Just Works   | Just Works      |
| DisplayOnly     | Just Works      | Just Works  | Just Works   | Passkey      | Passkey         |
| ...             |                 |             |              |              |                 |

(Из спеки Vol 3 Part H Table 2.8 для LE SC, или Vol 3 Part C для BR/EDR SSP.)

### 4. Хранилище ключей

```bash
sudo ls /var/lib/bluetooth/<your-adapter-bdaddr>/
sudo cat /var/lib/bluetooth/<adapter>/<device>/info
```

Объясни поля: `LinkKey`, `LongTermKey`, `PeripheralLongTermKey`, `IdentityResolvingKey`, `LocalSignatureKey`, `RemoteSignatureKey`.

### 5. Удаление и повторный pair

```bash
bluetoothctl remove AA:BB:CC:DD:EE:FF
# на устройстве — forget too
bluetoothctl pair AA:BB:CC:DD:EE:FF
```

Заметь, что заводится новый набор ключей.

## Критерии успеха

- Два разобранных лога: pair-bredr.md и pair-le.md.
- Заполненная IO capabilities матрица.
- Понимание содержимого `/var/lib/bluetooth/.../info`.
- Можешь объяснить «как Just Works отличается от Passkey по криптографической стороне».

## Расширения

- Сравни pairing с устройством, использующим LE Legacy (старая HRM-лента), и LE Secure Connections (свежий таг). Видно ли разница в `btmon`?
- Эксперимент: убей `bluetoothd` посреди pairing'а. Что произойдёт?
- Смоделируй pairing failure: удали `info` файл на одной стороне, попробуй подключиться. Отследи «PIN or Key Missing».

## Ресурсы

- Core Spec Vol 3 Part C (GAP).
- Core Spec Vol 3 Part H (SMP).
- Core Spec Vol 4 Part E (HCI), секции по SSP commands.
- BlueZ `doc/btmon-smp.rst` — разобранная трасса SMP.

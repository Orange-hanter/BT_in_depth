# Проект 12 — LE Scan + Advertise

## Цель

1. Сделать пассивный и активный LE-scan из C через raw HCI socket. Расшифровать AD-данные.
2. Сделать Linux-хост рекламирующимся через mgmt API и затем через BlueZ D-Bus.
3. Сравнить, что видно у клиента scanner-side.

## Что вы изучите

- LE_Set_Scan_Parameters / LE_Set_Scan_Enable.
- Active vs passive scan.
- Scan response (по запросу при active scan).
- Extended advertising (LE 5.0+): `LE_Set_Extended_Advertising_Parameters`.
- AD-types полностью (Core Spec Supplement).
- BlueZ `LEAdvertisingManager1` API.
- BlueZ `LEAdvertisement1` object props.

## Этапы

### 1. Scanner на C

Используй проект 04 как базу. Расширь:
- Декодер всех AD-types (см. CSS).
- Печатать manufacturer data в hex и попробовать угадать компанию по company-id.
- Активный scan: добавь читать scan response.

### 2. Список known company IDs

Из `Assigned Numbers`:
- 0x004C Apple
- 0x0006 Microsoft
- 0x0075 Samsung
- 0x00E0 Google
- 0x0157 Anhui Huami (Mi Band)
- 0x00C4 LG Electronics
- 0xFFFF "for testing"

Распознавать первые 2 байта в `0xFF` AD-type.

### 3. Advertise через BlueZ D-Bus

Запусти `templates/advertise.py`:

```bash
sudo python3 templates/advertise.py
```

На другом устройстве (телефоне с nRF Connect / другом Linux) сканируй — должно появиться `lab-adv`.

### 4. Свой advertise на C через mgmt API

Опкод `Add_Advertising` (0x003E, для legacy) или `Add_Extended_Advertising_Parameters` (0x0054):

```c
struct mgmt_cp_add_advertising {
    uint8_t  instance;
    uint32_t flags;
    uint16_t duration;
    uint16_t timeout;
    uint8_t  adv_data_len;
    uint8_t  scan_rsp_len;
    uint8_t  data[];   // adv_data || scan_rsp_data
} __attribute__((packed));
```

Build adv_data руками: `[02][01][06]` — Flags AD, LE General Discoverable + BR/EDR Not Supported. Затем `[03][03][0F][18]` — Complete 16-bit Service UUIDs (0x180F).

### 5. Extended Advertising (BT 5.0+)

```c
// LE_Set_Extended_Advertising_Parameters (0x08|0x0036)
// LE_Set_Extended_Advertising_Data (0x08|0x0037)
// LE_Set_Extended_Advertising_Enable (0x08|0x0039)
```

Это нужно для:
- Длинных advertisement (> 31 байт).
- Multiple advertising sets.
- Coded PHY (long range).

### 6. Эксперимент с интервалами

Установи `Advertising_Interval_Min/Max` низкий (20 мс — `0x0020`) и высокий (1 сек — `0x0640`). На приёмной стороне:
- При низком — устройство обнаруживается быстро, разряжает быстрее.
- При высоком — медленнее, но энергоэффективно.

Измерь время до обнаружения.

### 7. Анализ btmon

В btmon найди:
- `LE_Set_Advertising_Parameters` твой command.
- `LE_Set_Advertising_Data` payload.
- На стороне сканера: `LE_Advertising_Report` events.

Сравни байт-к-байт AD-data, посланный и принятый.

## Критерии успеха

- Scanner декодирует ≥ 10 разных AD-types корректно.
- Linux advertises с manufacturer data + service UUIDs.
- Phone scanner (nRF Connect) видит твой Linux точно так, как ожидается.
- На extended-advertise: payload > 31 байт прокидывается.

## Расширения

- Сделай BLE-beacon (iBeacon / Eddystone / AltBeacon формат).
- Реализуй RPA (Resolvable Private Address) — нужно `LE_Set_Random_Address` с правильной структурой + IRK.
- Сделай scanner с фильтрацией по company-id.

## Ресурсы

- Core Spec Vol 6 Part B.
- Core Spec Supplement.
- BlueZ `client/mgmt.c` — есть `add-adv` команда.
- nRF Connect tool — отличный кросс-валидатор.

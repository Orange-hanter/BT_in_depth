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

### 8. Маяки: iBeacon и Eddystone

Маяк рекламируется без возможности соединения, все данные лежат в AD-structures. Форматов два:

| Формат | Где лежит | Данные |
|---|---|---|
| iBeacon | Manufacturer Data, company 0x004C | `02 15`, UUID (16 байт), major (2), minor (2), мощность на 1 м (1) |
| Eddystone-URL | Service Data, UUID 0xFEAA | `10`, мощность на 0 м (1), код схемы (1), сжатый URL |

- major и minor в iBeacon — **big-endian**, хотя почти всё в Bluetooth little-endian.
- Мощность — число со знаком: `C5` — это −59 dBm.
- В Eddystone схема и окончания URL заменены кодами: `03` — `https://`, `07` — `.com`.
- Не всё с company ID 0x004C — iBeacon. Проверяй `02 15` и длину.

Рекламируй маяк через `LEAdvertisement1` с `Type = "broadcast"` и свойствами `ManufacturerData` или `ServiceData`. Добавь разбор обоих форматов в свой scanner. Рабочий пример — [check/beacon.py](../check/beacon.py); сначала напиши свой.

Расстояние по RSSI и мощности оценивается грубо: стена, рука или поворот антенны меняют RSSI сильнее, чем пара метров.

### 9. Фильтры контроллера (железо)

Без фильтров контроллер будит хост на каждый пакет рекламы. Сократить поток можно двумя способами:

1. **Дубликаты.** Поле `Filter_Duplicates = 1` в `LE_Set_Scan_Enable`.
2. **Filter Accept List.** `LE_Clear_Filter_Accept_List` (0x08|0x0010), `LE_Add_Device_To_Filter_Accept_List` (0x08|0x0011) с типом адреса и адресом, затем `Scanning_Filter_Policy = 1` в параметрах сканирования.

Посчитай отчёты за 10 секунд в четырёх режимах: без фильтров, с каждым отдельно и с обоими. Затем ответь:

- Что будет, если менять список во время сканирования с этим фильтром?
- Почему устройство с RPA пропадёт из списка после смены адреса и как это решает Resolving List? (См. [проект 32](project-32-privacy-access.md).)
- С фильтром дубликатов приложение не увидит изменения RSSI. Когда это мешает?

На стенде опыт не получится: `btvirt` принимает эти команды, но список не применяет. Как совместить команды сканирования с работой ядра, написано в [проекте 04](../02-hci/project-04-raw-hci.md), раздел «Если scan не работает».

## Критерии успеха

- Scanner декодирует ≥ 10 разных AD-types корректно.
- Linux advertises с manufacturer data + service UUIDs.
- Phone scanner (nRF Connect) видит твой Linux точно так, как ожидается.
- На extended-advertise: payload > 31 байт прокидывается.
- Scanner отличает iBeacon от других данных Apple и разбирает Eddystone-URL.

## Расширения

- Добавь форматы Eddystone-UID, Eddystone-TLM и AltBeacon.
- Рекламируйся с собственным RPA: `LE_Set_Random_Address` и генератор адреса из [проекта 32](project-32-privacy-access.md).
- Сделай scanner с фильтрацией по company-id.

## Ресурсы

- Core Spec Vol 6 Part B.
- Core Spec Supplement.
- BlueZ `client/mgmt.c` — есть `add-adv` команда.
- nRF Connect tool — отличный кросс-валидатор.

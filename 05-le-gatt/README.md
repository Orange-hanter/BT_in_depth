# Модуль 05 — LE и GATT

GATT — самый видимый «современный BT». Все IoT, wearable, sensors используют его. Этот модуль учит писать и клиентов, и серверов на трёх уровнях абстракции.

## Цели

- Понимать ATT-протокол: opcodes, MTU, error responses.
- GATT: services, characteristics, descriptors, properties, CCC.
- LE Advertising: types, AD-structure, intervals.
- LE Scanning: passive vs active, filter policies.
- Security: encryption requirements per attribute.
- Connection parameters: interval, latency, supervision timeout; их влияние на скорость.
- Приватность: RPA, IRK, bonding.
- Кэш GATT: Service Changed, Database Hash.
- Свой GATT server с custom service.
- GATT client с notify subscription.

## Чтение

- ★ Core Spec **Vol 3 Part F** «ATT».
- ★ Core Spec **Vol 3 Part G** «GATT».
- ★ Core Spec **Vol 6 Part B** «LE Link Layer».
- ★ Core Spec Supplement (CSS) — AD-structure detail.
- ★ Robin Heydon, _Bluetooth Low Energy: The Developer's Handbook_ (книга).
- BlueZ `doc/org.bluez.Gatt*.rst`, `doc/org.bluez.LEAdvertis*.rst`.

## Поток

1. [theory.md](theory.md) — модель соединения и GATT.
2. [warmup.md](warmup.md).
3. Проекты.
4. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                                  | Тема                              |
| -- | ----------------------------------------------------- | --------------------------------- |
| 12 | [project-12-scan-advertise.md](project-12-scan-advertise.md) | LE scan + LE advertise        |
| 13 | [project-13-gatt-client.md](project-13-gatt-client.md) | GATT-клиент: HRM, battery, custom |
| 14 | [project-14-gatt-server.md](project-14-gatt-server.md) | Свой GATT-сервер                  |
| 31 | [project-31-conn-params.md](project-31-conn-params.md) | Параметры соединения и скорость   |
| 32 | [project-32-privacy-access.md](project-32-privacy-access.md) | RPA, bonding, защита атрибутов |
| 33 | [project-33-gatt-cache.md](project-33-gatt-cache.md) | Кэш GATT, Service Changed     |

Проекты 31–33 добавлены позже остальных, поэтому номера не по порядку. Проходи их после 14.

## Критерий

Развернёте на nRF52840 / ESP32 GATT-устройство с custom service; на Linux напишете клиента, который обнаружит, подключится, найдёт service, прочитает characteristic, подпишется на notifications, обработает поток данных. И всё с осознанным debugging через `btmon`.

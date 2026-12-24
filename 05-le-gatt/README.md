# Модуль 05 — LE и GATT

GATT — самый видимый «современный BT». Все IoT, wearable, sensors используют его. Этот модуль учит писать и клиентов, и серверов на трёх уровнях абстракции.

## Цели

- Понимать ATT-протокол: opcodes, MTU, error responses.
- GATT: services, characteristics, descriptors, properties, CCC.
- LE Advertising: types, AD-structure, intervals.
- LE Scanning: passive vs active, filter policies.
- Security: encryption requirements per attribute.
- Connection parameters: interval, latency, supervision timeout.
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

1. [warmup.md](warmup.md).
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                                  | Тема                              |
| -- | ----------------------------------------------------- | --------------------------------- |
| 12 | [project-12-scan-advertise.md](project-12-scan-advertise.md) | LE scan + LE advertise        |
| 13 | [project-13-gatt-client.md](project-13-gatt-client.md) | GATT-клиент: HRM, battery, custom |
| 14 | [project-14-gatt-server.md](project-14-gatt-server.md) | Свой GATT-сервер                  |

## Критерий

Развернёте на nRF52840 / ESP32 GATT-устройство с custom service; на Linux напишете клиента, который обнаружит, подключится, найдёт service, прочитает characteristic, подпишется на notifications, обработает поток данных. И всё с осознанным debugging через `btmon`.

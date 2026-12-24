# Модуль 01 — Bluetooth Fundamentals

Здесь — карта стэка. Цель: понимать, _где_ что происходит, и какой уровень _отвечает_ за каждое поведение. Без этой карты дальше будет «магия».

## Цели модуля

- Разобрать архитектуру: controller + host, HCI как граница, профили как usage-policies.
- Различать BR/EDR и LE — это _два разных_ стэка, не «версии».
- Понять модели обнаружения (Inquiry / Advertising), pairing (BR/EDR SSP vs LE SC vs LE Legacy), security.
- Видеть, какие компоненты живут в ядре, какие — в bluetoothd, какие — в приложениях.

## Чтение

- ★ Core Spec **Vol 1 Part A** «Architecture» — обязательно.
- ★ Core Spec **Vol 3 Part C** «Generic Access Profile» — обзор.
- BlueZ `doc/` README.
- BlueZ `doc/btmon-*.rst` — разобранные примеры трасс.

## Поток модуля

1. [warmup.md](warmup.md) — собрать терминологию в голове.
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                                             | Тема                                |
| -- | ---------------------------------------------------------------- | ----------------------------------- |
| 01 | [project-01-stack-tour.md](project-01-stack-tour.md)             | Карта стэка от антенны до D-Bus     |
| 02 | [project-02-pairing-walkthrough.md](project-02-pairing-walkthrough.md) | Анатомия pairing'а BR/EDR и LE |

## Критерий завершения

Можете на бумаге нарисовать: путь нажатия клавиши с BT-клавиатуры — от радио-эфира, через HCI, через L2CAP/HID-profile, через `hidp` или uhid, в input subsystem, в `evdev`, до `xinput`. И место для каждого «обработчика».

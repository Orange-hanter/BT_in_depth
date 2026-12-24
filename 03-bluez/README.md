# Модуль 03 — BlueZ и D-Bus API

`bluetoothd` — главный демон. Он берёт kernel-level mgmt-сокет и L2CAP-сокеты, и оборачивает в высокоуровневые объекты на D-Bus. Этот модуль учит работать с этим API.

## Цели

- Знать структуру D-Bus объектов BlueZ.
- Уметь писать клиенты на Python (dbus-next) и C (sd-bus).
- Понимать роль агента pairing'а.
- Использовать mgmt-сокет напрямую (минуя bluetoothd).
- Разобрать BlueZ-источники: где главный loop, где profile registration, как обрабатываются HCI events.

## Чтение

- ★ BlueZ `doc/` — README'ы для каждого интерфейса. Главный справочник.
- ★ BlueZ source: `src/adapter.c`, `src/device.c`, `src/main.c`, `client/main.c`.
- `Documentation/networking/bluetooth/` в kernel.
- mgmt API: `doc/mgmt-api.txt` в bluez sources.

## Поток модуля

1. [warmup.md](warmup.md).
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                              | Тема                                  |
| -- | ------------------------------------------------- | ------------------------------------- |
| 06 | [project-06-dbus-tour.md](project-06-dbus-tour.md)| D-Bus тур по `org.bluez`              |
| 07 | [project-07-agent.md](project-07-agent.md)        | Свой Pairing Agent с custom UX        |
| 08 | [project-08-mgmt-api.md](project-08-mgmt-api.md)  | Прямая работа с mgmt-сокетом из C     |

## Критерий

Можете без `bluetoothctl` и `btmgmt`: написать программу, которая через D-Bus сканирует устройства, выбирает по имени, инициирует pair с custom agent (passkey подаётся из программы), и потом подключается к нужному профилю.

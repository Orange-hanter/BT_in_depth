# Checkpoint — Модуль 03

## Вопросы

Сверка — [answers.md](answers.md).

1. Какие интерфейсы есть у объекта адаптера `/org/bluez/hci0`?
2. Что такое `SetDiscoveryFilter` и зачем нужен?
3. Что такое `org.freedesktop.DBus.ObjectManager` и зачем у BlueZ всё через него?
4. Что такое Agent, какие методы он реализует?
5. Чем `KeyboardDisplay` отличается от `DisplayYesNo` capability?
6. Что такое mgmt-сокет и чем отличается от raw HCI сокета?
7. Какой `HCI_CHANNEL_*` нужен для mgmt?
8. Что произойдёт, если `bluetoothd` сломан, а ты используешь mgmt напрямую?
9. Где BlueZ хранит agent registration?
10. Какие capabilities нужны для mgmt-сокета?

## Задачи

- [ ] `bt-cli list/scan/connect/listen` работает на dbus-fast.
- [ ] Свой Agent с custom UX обрабатывает все типы запросов.
- [ ] C-программа через mgmt-сокет делает power on + LE scan.
- [ ] Можешь объяснить, какие HCI commands BlueZ генерирует при `Device1.Connect()`.

## Мини-задача

Запиши `btmon`-сессию `bluetoothctl pair AA:BB:..`. Затем твоя mgmt-программа делает то же самое (`Pair_Device` opcode 0x0019). Сравни две сессии. Должно быть _идентично_ на уровне HCI (за исключением timing'а).

Если есть различия — найди, какой mgmt-параметр их вызывает.

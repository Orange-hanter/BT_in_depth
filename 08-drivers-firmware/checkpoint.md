# Checkpoint — Модуль 08

## Вопросы

Сверка — [answers.md](answers.md).

1. Что делает `btusb` и зачем нужны vendor-helpers (btintel и др.)?
2. Как Linux идентифицирует подключённый USB BT-донгл?
3. Где живут firmware-blob'ы для BT-чипов?
4. Что такое `BTUSB_*` quirks в `usb_device_id` таблице?
5. Почему firmware Intel BT нельзя «просто пропатчить» силами community?
6. Чем `hci_register_dev` отличается от `hci_alloc_dev`?
7. Структура `struct hci_dev` — назови 5 ключевых полей.
8. Как Linux отправляет HCI command в driver? Какая callback'а?
9. `hci_recv_frame` — кто и кому посылает?
10. Что такое `HCI_VIRTUAL` bus type и где используется?

## Задачи

- [ ] Знаешь точный путь init'а своего BT-контроллера, с vendor-командами.
- [ ] Сделал extract + understand firmware-файла.
- [ ] Свой fake-driver грузится и видит bluetoothctl.
- [ ] Fake LE-advertiser виден через scan.

## Мини-задача

Найди в `drivers/bluetooth/btusb.c` секцию `static const struct usb_device_id btusb_table[]`. Найди ID своего контроллера. Какой driver_info bitmap? Какие функции из btusb.c будут вызваны при init с этими flag'ами? Открой и пройдись по коду.

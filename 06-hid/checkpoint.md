# Checkpoint — Модуль 06

## Вопросы

Сверка — [answers.md](answers.md).

1. Чем HID Profile отличается от HOGP по транспорту?
2. Какие L2CAP PSM использует BR/EDR HID?
3. Какие GATT characteristics обязательны для HOGP?
4. Что такое Report Descriptor? Где он живёт в BlueZ-стеке?
5. Зачем нужен hidraw в дополнение к evdev?
6. Что делает kernel-модуль `hidp`?
7. Чем `/dev/uhid` отличается от `/dev/hidg*` (USB HID gadget)?
8. Чем sniff mode помогает мышиной latency?
9. Что такое LE Connection Update procedure и кому она полезна?
10. Что такое HID-BPF (Linux 6.3+)?

## Задачи

- [ ] Виртуальная клавиатура через uhid работает.
- [ ] Полный разбор Report Descriptor своей реальной BT-клавиатуры.
- [ ] Latency-замер (хотя бы порядок) реальной клавиатуры.
- [ ] Linux эмулирует BT-клавиатуру для phone'а (HOGP).
- [ ] `lab-notes/<my-device>.md` с разбором проблемы (если есть) и предложенными решениями.

## Мини-задача

Сделай минимальный «macro player»: программа читает текстовый файл, для каждой строки эмулирует ввод через HOGP. Когда подключёна к phone'у — может «печатать» SMS-сообщение или search query.

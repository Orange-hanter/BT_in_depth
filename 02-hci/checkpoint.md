# Checkpoint — Модуль 02

## Вопросы

Сверка — [answers.md](answers.md).

1. Структура HCI command пакета на H4. Все поля.
2. Структура HCI event пакета.
3. Структура ACL пакета. Что такое PB Flag?
4. Что такое CID в L2CAP? Назови 4 фиксированных.
5. Чем `HCI_CHANNEL_RAW` отличается от `HCI_CHANNEL_USER`?
6. Что делает `LE_Set_Scan_Parameters` и какие у него ключевые поля?
7. Чем активный scan отличается от пассивного?
8. Структура `LE_Advertising_Report`. Какие поля у каждого report?
9. Что такое flow control в HCI? Зачем нужен `Number_Of_Completed_Packets`?
10. От какой даты отсчитывается timestamp в btsnoop и как перевести его в Unix time?

## Задачи

- [ ] Парсер HCI command/event/ACL/ATT работает на ≥ 20 разных пакетах.
- [ ] Своя мини-`hcitool` поддерживает `info`, `scan-le`, `connect-le`, `disconnect`.
- [ ] btsnoop-parser выдаёт reasonable отчёт для реальной сессии.
- [ ] Можешь _глядя_ на hex-стрингу длиной 4–10 байт сказать, что это за HCI command/event.

Без железа: трассы и задания — в [samples/](../samples/README.md).

## Мини-задача

Дано:
```
< 01 0d 20 19 60 00 60 00 00 00 aa bb cc dd ee ff 00 18 00 28 00 00 00 2a 00 00 00 00 00
```

Что это за команда? Что значит каждый байт? (Подсказка: LE_Create_Connection, opcode 0x200d.)

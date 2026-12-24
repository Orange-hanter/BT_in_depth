# Checkpoint — Модуль 09

## Вопросы

Сверка — [answers.md](answers.md).

1. Почему пассивный sniffing не может расшифровать LE SC traffic?
2. Какой sniffer стоит купить первым — nRF52840 dongle, CC2652P (Sniffle) или Ubertooth, и почему?
3. Что такое hop sequence в LE, и почему sniffer должен «следовать»?
4. Когда MITM на BLE возможен и когда нет?
5. Какое отличие Just Works pairing от Authenticated с точки зрения MITM?
6. Что такое frida и зачем нужна для RE BLE app?
7. Какие vendor HCI commands использует InternalBlue для Broadcom?
8. Что такое btsnoop_hci.log на Android и где его взять?
9. Как декомпилировать APK?
10. Что такое DMCA exception для security research?

## Задачи

- [ ] Записан и проанализирован btsnoop пассивного sniffer'а.
- [ ] Понимаешь, как MITM работает (теоретически или практически).
- [ ] (Если Broadcom) Использовал InternalBlue для read-memory.
- [ ] Сделал успешный reverse vendor-protocol хотя бы одного устройства.
- [ ] Написал свой клиент, выполняющий одну функцию.

## Мини-задача

Возьми Android btsnoop log своего любимого приложения (или эмуляции). В Wireshark выдели:
- Adv → connect.
- Service discovery.
- Первые 5 уникальных write/read операций.

В `vendor-proto.md` зафиксируй, какие они и в какой последовательности.

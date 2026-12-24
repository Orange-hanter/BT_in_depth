# Checkpoint — Модуль 00

## Задачи

- [ ] `hciconfig -a` показывает `UP RUNNING`.
- [ ] `btmon` живёт в фоне, файлы btsnoop пишутся.
- [ ] Pair хотя бы одно устройство.
- [ ] Знаю вендор и чипсет своего контроллера (Intel/Realtek/Broadcom/QCA/MTK).
- [ ] BlueZ и kernel sources склонированы.
- [ ] PipeWire запущен, видит BT-аудио-устройство как card.
- [ ] Wireshark открывает live `bluetooth-monitor`.

## Вопросы

Сверка — [answers.md](answers.md).

1. Где живут BT firmware-blob'ы в системе?
2. Чем отличается `bluetoothctl` от `btmgmt` по уровню?
3. Что такое `rfkill` и зачем нужен для BT?
4. Какой systemd-unit отвечает за `bluetoothd`?
5. Где в `/sys/` представлен контроллер?
6. Зачем для capture в Wireshark нужны capabilities на `dumpcap`?

## Сохрани baseline

В `~/lab/bt/notes/baseline.md`:

```
## Hardware
- Controller: <vendor> <chipset>, USB ID xxxx:yyyy
- Connected devices: ...

## Software
- Kernel: 6.x.y
- BlueZ: 5.xx
- PipeWire: 1.x.y

## What works
- Pair: yes/no
- A2DP: yes/no
- HFP: yes/no
- LE scan: yes/no

## Known issues
- ...
```

Этот документ — отправная точка модулей 6–8 (HID, Audio, Drivers). Без него непонятно, что улучшилось.

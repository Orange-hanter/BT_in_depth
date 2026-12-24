# Warmup — Модуль 01

## 1. Терминологическая зарядка

Перед всем — на бумаге (или в notes) ответь на вопросы (если не знаешь — открой [GLOSSARY.md](../GLOSSARY.md)):

- Что такое HCI? Между чем и чем?
- Чем BR/EDR отличается от LE?
- Что такое L2CAP?
- Что такое профиль (GATT, A2DP, HFP, HID — назови назначение каждого)?
- Что такое BD_ADDR? А Random Address?
- Чем `bond` отличается от `pair`?
- Что такое `bluetoothd` и какие интерфейсы он экспонирует?

## 2. Схема архитектуры

Нарисуй (можно ASCII в файле) схему:

```
[application]
     │ (D-Bus / sockets)
     ▼
[bluetoothd, profiles]   userland
─────────────────────────────────
[net/bluetooth/* in kernel]      kernel
     │
     ▼
[hci_sock / l2cap / etc]
     │
     ▼
[btusb / hci_uart driver]
     │
     ▼  HCI transport (USB H4, UART H4/H5/3-wire)
─────────────────────────────────
[BT controller chip — firmware]
     │
     ▼ radio
```

## 3. Тур по `/sys/`

```bash
ls /sys/class/bluetooth/
ls -l /sys/class/bluetooth/hci0/
cat /sys/class/bluetooth/hci0/address
cat /sys/class/bluetooth/hci0/idVendor 2>/dev/null
cat /sys/class/bluetooth/hci0/manufacturer
```

Что показывает каждый атрибут? Какие из них read-only?

## 4. Какие модули загружены

```bash
lsmod | grep -E 'bluetooth|btusb|hci_uart|bt[a-z]+|hidp|rfcomm'
```

Для каждого модуля посмотри `modinfo <name>` — описание и автор.

## 5. Глянуть `btmon` без действий

```bash
sudo btmon
# в соседнем терминале:
bluetoothctl power off
bluetoothctl power on
# вернись и посмотри, что было залогировано
```

Заметь команды (`<`) и события (`>`).

## 6. Какие D-Bus интерфейсы экспонирует BlueZ

```bash
busctl tree org.bluez | head -40
busctl introspect org.bluez /org/bluez/hci0 | head -50
```

## Готов?

Идём в [project-01-stack-tour.md](project-01-stack-tour.md).

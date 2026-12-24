# Capstone 29 — Свой минимальный BT-стек (без BlueZ)

## Цель

Написать с нуля минимальный host-side BT-стек на C/Rust, заменяющий BlueZ для одного use-case (например, GATT-клиент). Это даёт _полное_ понимание архитектуры.

## Что вы изучите

- Все слои стека своими руками.
- Event loop поверх raw HCI socket.
- L2CAP реализация: signaling, channels, fragmentation, ERTM (опц.).
- ATT реализация: opcodes, MTU, error handling.
- Опционально: SMP реализация для pairing.

## Подход

Используй `HCI_CHANNEL_USER` — exclusive контроль контроллера. Тогда kernel не _мешается_, и весь стек ты строишь сам.

## Этапы

### 1. HCI слой

Дай взять контроль (down kernel-side state):

```c
ioctl(s, HCIDEVDOWN, dev_id);
```

Открой `HCI_CHANNEL_USER`:

```c
addr.hci_channel = HCI_CHANNEL_USER;
```

Теперь у тебя exclusive access.

Реализуй:
- Командный pipeline: `send_command(opcode, params, callback_on_complete)`.
- Event router: на каждый event тип — список subscribers.
- Flow control: учёт `Number_Of_Completed_Packets`.

### 2. Init sequence

```
Reset
Read_Local_Version
Read_Local_Supported_Commands
Set_Event_Mask
LE_Set_Event_Mask
LE_Read_Buffer_Size
Read_BD_ADDR
```

После всего — controller готов.

### 3. ACL слой

Прими ACL пакет, разбери header, переслай в L2CAP-слой.

### 4. L2CAP

Реализуй:
- Fixed channels: 0x0001 (sig), 0x0004 (ATT), 0x0005 (LE sig), 0x0006 (SMP).
- Dynamic channels (опц.).
- Signaling commands: CONNECTION_REQUEST, CONFIGURATION_REQUEST, и т.д. (BR/EDR) или CREDIT_BASED_CONNECTION_REQUEST (LE CoC).
- Fragmentation: длинные L2CAP-PDU делятся на несколько ACL-pdu.
- Reassembly.

### 5. ATT

Минимум:
- `Exchange_MTU_Request/Response`.
- `Read_By_Group_Type_Request` (service discovery).
- `Read_By_Type_Request` (characteristic discovery).
- `Find_Information_Request` (descriptor discovery).
- `Read_Request`, `Read_Response`.
- `Write_Request`, `Write_Response`.
- `Handle_Value_Notification` (incoming).

### 6. Сценарий

Пусть твой стек:
1. Init контроллер.
2. Start LE scan.
3. Найдёт target по имени.
4. Stop scan.
5. LE Create Connection.
6. ATT MTU exchange.
7. Service discovery.
8. Read battery characteristic.
9. Disconnect.

Без единой строки BlueZ.

### 7. Архитектура

Раздели по слоям:

```
hci/      — socket, command queue, event router
acl/      — фрагментация
l2cap/    — channels
att/      — opcodes
gatt/     — services / characteristics abstraction
client/   — high-level API: discover, read, write, notify
```

### 8. Тесты

- Unit-тесты для парсеров пакетов.
- Integration-тест: с одного контроллера твой стек, с другого — bleak (с BlueZ как baseline).
- Compare `btmon` логов твоего стека и bleak'а — должны быть похожи на ATT-уровне.

### 9. Опционально: SMP

LE pairing — отдельная большая часть. Just Works достаточно для эксперимента:
- LE Secure Connections ECDH.
- AES-CMAC.
- LTK derivation.

См. Vol 3 Part H Section 2.4.

## Критерии успеха

- Стек выполняет полный «discover → connect → read» сценарий.
- Без BlueZ (он не запущен).
- Работает на двух разных контроллерах (если есть).
- Документация architecture-документ + примеры использования.

## Расширения

- Реализуй GATT server, не только client.
- Реализуй L2CAP CoC для file transfer.
- Реализуй полный SMP для encrypted communication.
- Перенеси на embedded (NuttX, Zephyr).

## Существующие альтернативы

Для inspiration:
- **mynewt-nimble** — open-source BT-stack от Apache Mynewt.
- **Zephyr Bluetooth** — стек в RTOS.
- **bluekitchen/btstack** — embeddable BT-stack.
- **ipworks** — proprietary, но обзор архитектуры полезен.

## Ресурсы

- Bluetooth Core spec.
- mynewt-nimble source: https://github.com/apache/mynewt-nimble.
- BlueZ tree (читай как «другой образец», не копируй).
- Heydon's book.

# Ответы: 08-drivers-firmware

Сначала ответь сам на вопросы из [checkpoint.md](checkpoint.md), потом сверься.

**1. Что делает `btusb` и зачем нужны vendor-helpers (btintel и др.)?**

`btusb` — транспорт: регистрирует `hci_dev` и передаёт HCI-пакеты через USB endpoints. Вендорная инициализация (загрузка firmware, настройка, чтение версии) у каждого производителя своя и вынесена в `btintel`, `btrtl`, `btbcm`, `btmtk`; `btusb` вызывает её из `hdev->setup`.

**2. Как Linux идентифицирует подключённый USB BT-донгл?**

По классу интерфейса `e0/01/01` (Wireless, RF, Bluetooth) в `btusb_table`. Устройства с особенностями дополнительно ищутся по VID:PID в `quirks_table`.

**3. Где живут firmware-blob'ы для BT-чипов?**

В `/lib/firmware/`, по вендорам: `intel/`, `rtl_bt/`, `brcm/`, `qca/`, `mediatek/`.

**4. Что такое `BTUSB_*` quirks в `usb_device_id` таблице?**

Флаги в `driver_info`, которые меняют поведение `btusb` для конкретного устройства: выбор вендорной ветки (`BTUSB_REALTEK`, `BTUSB_INTEL_COMBINED`), запрет (`BTUSB_IGNORE`), обход ошибок (`BTUSB_WRONG_SCO_MTU`).

**5. Почему firmware Intel BT нельзя «просто пропатчить» силами community?**

Загрузчик в чипе проверяет подпись (RSA, у новых — ECDSA) и не запустит изменённый код. Приватный ключ есть только у Intel.

**6. Чем `hci_register_dev` отличается от `hci_alloc_dev`?**

`hci_alloc_dev` выделяет и инициализирует структуру, пользователь ничего не видит. `hci_register_dev` публикует её: номер `hciN`, sysfs, событие для mgmt, запуск настройки. Поля и callbacks заполняют между этими вызовами.

**7. Структура `struct hci_dev` — назови 5 ключевых полей.**

`name`, `bus` (`HCI_USB`, `HCI_UART`…), callbacks `open`, `close`, `send`, `setup`, состояние `flags` (`HCI_UP`, `HCI_RUNNING`), буферы `acl_mtu` и `acl_cnt`, очереди `rx_q` и `cmd_q`.

**8. Как Linux отправляет HCI command в driver? Какая callback'а?**

Кладёт команду в `cmd_q`, а worker вызывает `hdev->send(hdev, skb)`. Тип пакета — в `hci_skb_pkt_type(skb)`; `btusb` отправляет команды через control endpoint.

**9. `hci_recv_frame` — кто и кому посылает?**

Драйвер — ядру стека. Драйвер собрал пакет от контроллера, проставил тип и передал skb; `hci_core` кладёт его в `rx_q` и обрабатывает в worker'е.

**10. Что такое `HCI_VIRTUAL` bus type и где используется?**

Значение 0 поля `hdev->bus`: контроллер без физической шины. Его использует `hci_vhci`, на котором работают `btvirt` и [lab/](../lab/README.md).

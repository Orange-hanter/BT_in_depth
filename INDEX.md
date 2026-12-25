# Индекс всех проектов

★ простой, ★★ средний, ★★★ сложный, ★★★★ capstone.

| #  | Модуль                | Проект                                                                          | Часы | ★    |
| -- | --------------------- | ------------------------------------------------------------------------------- | ---- | ---- |
| 00 | setup                 | [Сборка BT-лаборатории](00-setup/project-00-lab.md)                              | 6    | ★    |
| 01 | fundamentals          | [Stack tour: от пина антенны до D-Bus](01-fundamentals/project-01-stack-tour.md) | 6    | ★    |
| 02 | fundamentals          | [Анатомия pairing'а: BR/EDR и LE](01-fundamentals/project-02-pairing-walkthrough.md) | 6 | ★★ |
| 03 | hci                   | [HCI sniffer: btmon → human-readable](02-hci/project-03-hci-sniffer.md)         | 8    | ★★   |
| 04 | hci                   | [Raw HCI socket: своя `hcitool`](02-hci/project-04-raw-hci.md)                  | 8    | ★★★  |
| 05 | hci                   | [btsnoop parser](02-hci/project-05-btsnoop-parser.md)                           | 8    | ★★   |
| 06 | bluez                 | [D-Bus тур по `org.bluez`](03-bluez/project-06-dbus-tour.md)                    | 5    | ★    |
| 07 | bluez                 | [Свой Pairing Agent](03-bluez/project-07-agent.md)                              | 8    | ★★   |
| 08 | bluez                 | [Mgmt-сокет напрямую](03-bluez/project-08-mgmt-api.md)                          | 7    | ★★★  |
| 09 | l2cap-sco             | [Echo-сервер на L2CAP](04-l2cap-sco/project-09-l2cap-server.md)                 | 6    | ★★   |
| 10 | l2cap-sco             | [RFCOMM serial bridge](04-l2cap-sco/project-10-rfcomm.md)                       | 6    | ★★   |
| 11 | l2cap-sco             | [SCO/eSCO audio dump](04-l2cap-sco/project-11-sco-audio.md)                     | 8    | ★★★  |
| 12 | le-gatt               | [Scan + advertise](05-le-gatt/project-12-scan-advertise.md)                     | 10   | ★★   |
| 13 | le-gatt               | [GATT-клиент: heart rate / battery](05-le-gatt/project-13-gatt-client.md)       | 12   | ★★★  |
| 14 | le-gatt               | [Свой GATT-сервер](05-le-gatt/project-14-gatt-server.md)                        | 10   | ★★★  |
| 31 | le-gatt               | [Параметры соединения и скорость](05-le-gatt/project-31-conn-params.md)         | 8    | ★★★  |
| 32 | le-gatt               | [Приватность и доступ к атрибутам](05-le-gatt/project-32-privacy-access.md)     | 8    | ★★★  |
| 33 | le-gatt               | [Кэш GATT и Service Changed](05-le-gatt/project-33-gatt-cache.md)               | 6    | ★★★  |
| 15 | hid                   | [Виртуальная клавиатура через uhid](06-hid/project-15-uhid-virtual.md)          | 6    | ★★   |
| 16 | hid                   | [Отладка реальной BT-клавиатуры/мыши](06-hid/project-16-debug-hid-device.md)    | 6    | ★★   |
| 17 | hid                   | [Linux как BT-клавиатура для другого хоста](06-hid/project-17-emulate-host.md)       | 6    | ★★★  |
| 18 | audio                 | [A2DP стек: от sink до колонок](07-audio/project-18-a2dp-stack.md)              | 10   | ★★★  |
| 19 | audio                 | [HFP: гарнитура в звонке](07-audio/project-19-hfp.md)                           | 8    | ★★★  |
| 20 | audio                 | [LE Audio: BAP/PACS, LC3](07-audio/project-20-le-audio.md)                      | 10   | ★★★  |
| 21 | drivers-firmware      | [btusb tracing и chipset ID](08-drivers-firmware/project-21-btusb-debug.md)     | 6    | ★★   |
| 22 | drivers-firmware      | [Firmware load: вытащить blob, понять, заменить](08-drivers-firmware/project-22-firmware-load.md) | 8 | ★★★ |
| 23 | drivers-firmware      | [Свой kernel-driver для BT-устройства](08-drivers-firmware/project-23-custom-driver.md) | 10 | ★★★ |
| 24 | reverse-engineering   | [Пассивный sniffing с nRF52 / Ubertooth](09-reverse-engineering/project-24-passive-sniff.md) | 8 | ★★★ |
| 25 | reverse-engineering   | [MITM через эмуляцию: GATTacker / свой прокси](09-reverse-engineering/project-25-mitm-emulate.md) | 10 | ★★★ |
| 26 | reverse-engineering   | [Извлечение прошивки контроллера](09-reverse-engineering/project-26-firmware-extract.md) | 8 | ★★★ |
| 27 | reverse-engineering   | [Reverse vendor-протокола приложения](09-reverse-engineering/project-27-vendor-protocol.md) | 8 | ★★★ |
| 28 | capstone              | [Fix real device: kbd/mouse/headphones](10-capstone/project-28-fix-real-device.md) | 60+ | ★★★★ |
| 29 | capstone              | [Свой userland BT-стек (минимальный)](10-capstone/project-29-custom-host-stack.md) | 80+ | ★★★★ |
| 30 | capstone              | [Vendor dongle: reverse + clean-room driver](10-capstone/project-30-vendor-dongle.md) | 60+ | ★★★★ |

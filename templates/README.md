# Templates

Стартовые скелеты для BT-проектов.

| Файл                                              | Назначение                                  |
| ------------------------------------------------- | ------------------------------------------- |
| [hci-raw.c](hci-raw.c)                            | C: открыть raw HCI-сокет, послать команду, прочесть event |
| [btsnoop-parser.py](btsnoop-parser.py)            | Python: разбор btsnoop файла                |
| [gatt-server-skeleton.py](gatt-server-skeleton.py)| Python: GATT-сервер через BlueZ D-Bus       |
| [gatt-client-skeleton.py](gatt-client-skeleton.py)| Python: GATT-клиент с notifications         |
| [dbus-listener.py](dbus-listener.py)              | Python: подписка на PropertiesChanged BlueZ |
| [advertise.py](advertise.py)                      | Python: LE Advertisement через BlueZ        |
| [le-l2cap-server.c](le-l2cap-server.c)            | C: L2CAP socket server (LE CoC + classic)   |
| [uhid-keyboard.c](uhid-keyboard.c)                | C: virtual HID keyboard через uhid          |
| [Makefile](Makefile)                              | Сборка C-шаблонов                           |

## Использование

```bash
cp ~/.../templates/hci-raw.c mylab/hci.c
cp ~/.../templates/Makefile  mylab/
cd mylab && make
```

## Зависимости

```bash
# для C
sudo apt install libbluetooth-dev bluez

# для Python
pip install dbus-next bleak     # bleak — кросс-платформенный alt
```

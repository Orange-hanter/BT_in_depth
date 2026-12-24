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
# из корня курса
mkdir -p ~/lab/bt/hci && cp templates/hci-raw.c templates/Makefile ~/lab/bt/hci/
cd ~/lab/bt/hci && make hci-raw
```

Python-шаблоны `advertise.py` и `gatt-server-skeleton.py` принимают имя адаптера первым аргументом, `gatt-client-skeleton.py` — вторым; по умолчанию `hci0`. Запустить их без железа можно на [стенде](../lab/README.md).

## Зависимости

```bash
# для C
sudo apt install libbluetooth-dev bluez

# для Python
python3 -m venv ~/lab/bt/.venv && . ~/lab/bt/.venv/bin/activate
pip install dbus-fast bleak     # bleak — кросс-платформенный клиент
```

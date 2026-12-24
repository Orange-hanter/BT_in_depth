# btmgmt cheatsheet

`btmgmt` — CLI поверх mgmt-сокета. Ниже уровня bluetoothctl: работает напрямую с ядром, обходя bluetoothd для большинства команд.

## Запуск

```bash
sudo btmgmt                              # интерактивный
sudo btmgmt -i 0 info                    # отдельная команда на hci0
btmgmt --version
```

## Базовая информация

```
info                                     # all about controller
extinfo                                  # extended
revision
commands                                 # supported mgmt commands
```

## Power и режимы

```
power on / off
le on / off                              # включить LE-стек
bredr on / off                           # включить BR/EDR
connectable on / off
discov yes / no / limited [timeout]      # discoverable
linksec on                               # link-level security
ssp on                                   # Secure Simple Pairing
hs on                                    # High Speed (если есть)
sc on / off / only                       # Secure Connections
privacy on / off
advertising on / off
fast-conn on
debug-keys on / off
```

## Сканирование

```
find                                     # BR/EDR + LE discovery
find -l                                  # LE only
find -b                                  # BR/EDR only
stop-find
```

## Pairing / Bonding

```
pair AA:BB:CC:DD:EE:FF                   # автоматический pair
pair -c 0x03 -t 1 AA:BB:..               # IO capability + тип адреса
unpair AA:BB:..
disconnect AA:BB:..
io-cap 0x03                              # задать IO capability
```

IO capabilities коды:
- 0x00 DisplayOnly
- 0x01 DisplayYesNo
- 0x02 KeyboardOnly
- 0x03 NoInputNoOutput
- 0x04 KeyboardDisplay

Типы адреса (`-t`): 0 — BR/EDR, 1 — LE Public, 2 — LE Random.

## Whitelist (Filter Accept List)

```
add-device AA:BB:..
del-device AA:BB:..
clr-devices
```

## Keys

```
keys                                     # Load Link Keys
ltks                                     # Load Long Term Keys
irks [--local index] [--file path]       # Load Identity Resolving Keys
```

⚠ Эти команды не показывают ключи, а _загружают_ список в ядро. Без аргументов загружается пустой список: ядро забудет ключи, которые передал `bluetoothd`. Сами ключи лежат в `/var/lib/bluetooth/<adapter>/<device>/info`.

## Manufacturer / experimental

```
expinfo                                  # список экспериментальных фич
exp-iso on / off                         # ISO-сокеты (LE Audio)
exp-debug, exp-privacy, exp-quality, exp-offload
```

## LE Advertising

```
advinfo                                  # возможности и активные instance
add-adv [options] <instance_id>
rm-adv <instance_id>
clr-adv
```

## Параметры соединения LE

```
conn-info AA:BB:..
get-clock AA:BB:..
```

## Класс устройства (CoD)

```
info                                     # текущий класс — в строке class
class 1 12                               # major=1 Computer, minor=12 Laptop
```

## Local OOB data

```
local-oob
remote-oob [-t type] [-r rand192] [-h hash192] [-R rand256] [-H hash256] AA:BB:..
```

## Скриптовое использование

```bash
sudo btmgmt -i 0 power on
sudo btmgmt -i 0 info | grep -E "^\s+addr"

# через stdin
echo -e "power on\nfind -l\nstop-find" | sudo btmgmt
```

## Когда btmgmt лучше bluetoothctl

- Когда `bluetoothd` сломан или не нужен.
- Когда нужен прямой контроль над kernel mgmt API.
- В скриптах startup, до старта `bluetoothd`.
- Для отладки kernel-side проблем (минус один уровень переменных).

## Когда bluetoothctl лучше

- Когда работаешь с D-Bus-приложениями (PipeWire, profiles, GATT services).
- Когда нужен агент (pairing UX).
- Когда BlueZ профили необходимы (A2DP, HFP, HID).

## Внутри: что такое mgmt

`mgmt` — это специальный канал raw HCI-сокета с `BTPROTO_HCI`, `HCI_CHANNEL_CONTROL`. Через него ядро принимает «management commands» и отдаёт mgmt-events. Это API между ядром и userland-stack'ом.

Команды описаны в исходниках BlueZ: `doc/mgmt-protocol.rst` (до переезда на rst — `doc/mgmt-api.txt`). В дереве ядра этой документации нет.

В проекте 08 будем работать с mgmt-сокетом напрямую из C.

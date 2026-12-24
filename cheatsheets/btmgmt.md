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
discov on / off [timeout]                # discoverable
linksec on                               # link-level security
ssp on                                   # Secure Simple Pairing
hs on                                    # High Speed (если есть)
sc on                                    # Secure Connections (LE)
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
pair -c 0x0d AA:BB:..                    # с IO capability
unpair AA:BB:..
disconnect AA:BB:..
io-cap                                   # вывести текущую capability
```

IO capabilities коды:
- 0x00 DisplayOnly
- 0x01 DisplayYesNo
- 0x02 KeyboardOnly
- 0x03 NoInputNoOutput
- 0x04 KeyboardDisplay

## Whitelist (Filter Accept List)

```
add-device AA:BB:..
del-device AA:BB:..
clr-devices
```

## Keys

```
keys                                     # bond keys
ltks                                     # LE Long Term Keys
irks                                     # LE Identity Resolving Keys
csrks                                    # LE Connection Signature Resolving Keys
```

## Manufacturer / experimental

```
exp-features                             # список экспериментальных фич
exp <uuid> on                            # включить экспериментальную
```

## LE Advertising

```
add-adv <param>
clr-adv
```

## Параметры соединения LE

```
conn-info AA:BB:..
clock AA:BB:..
```

## Класс устройства (CoD)

```
class                                    # текущий
class 0x02 0x04                          # set major=Phone, minor=Smart watch
```

## Local OOB data

```
local-oob
remote-oob AA:BB:.. <hash> <rand>
```

## Скриптовое использование

```bash
btmgmt -i 0 -- power on
btmgmt -i 0 -- info | grep -E "^\s+addr"

# через stdin
echo -e "power on\nfind -l\nstop-find" | sudo btmgmt
```

## Когда btmgmt лучше bluetoothctl

- Когда `bluetoothd` сломан или не нужен.
- Когда нужен прямой контроль над kernel mgmt API.
- В скриптах startup (быстрее).
- Для отладки kernel-side проблем (минус один уровень переменных).

## Когда bluetoothctl лучше

- Когда работаешь с D-Bus-приложениями (PipeWire, profiles, GATT services).
- Когда нужен агент (pairing UX).
- Когда BlueZ профили необходимы (A2DP, HFP, HID).

## Внутри: что такое mgmt

`mgmt` — это специальный канал raw HCI-сокета с `BTPROTO_HCI`, `HCI_CHANNEL_CONTROL`. Через него ядро принимает «management commands» и отдаёт mgmt-events. Это API между ядром и userland-stack'ом.

Команды описаны в `linux/Documentation/bluetooth/mgmt-api.txt` (в дереве ядра).

В проекте 08 будем работать с mgmt-сокетом напрямую из C.

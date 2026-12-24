# bluetoothctl cheatsheet

Интерактивный CLI поверх D-Bus API BlueZ. Не «низкий уровень», но самый продуктивный «верх».

## Запуск

```bash
bluetoothctl                # интерактивный shell
bluetoothctl --version
bluetoothctl -- <команда>   # одна команда, без shell
```

## Базовое управление контроллером

```
list                        # все hciX
show                        # информация о default контроллере
show 00:11:22:33:44:55      # о конкретном
select 00:11:22:33:44:55
power on / off
agent on / off
discoverable on / off
discoverable-timeout 0       # навечно
pairable on / off
default-agent
```

## Обнаружение и pairing

```
scan on / off                # BR/EDR + LE одновременно
scan le on                   # только LE
scan bredr on                # только BR/EDR

devices                      # все известные
devices Paired               # только paired
devices Bonded
devices Trusted
devices Connected

pair AA:BB:CC:DD:EE:FF
trust AA:BB:CC:DD:EE:FF
connect AA:BB:CC:DD:EE:FF
disconnect
remove AA:BB:CC:DD:EE:FF
```

## Информация об устройстве

```
info AA:BB:CC:DD:EE:FF
```

Покажет UUIDs сервисов, имя, alias, тип адреса (public/random), RSSI, manufacturer data.

## Agent (для pairing UX)

```
agent on
agent KeyboardDisplay        # capability: keyboard+display
agent NoInputNoOutput
agent DisplayYesNo
agent DisplayOnly
agent KeyboardOnly
default-agent                # сделать активным
```

Когда удалённое устройство хочет pair — agent попросит у тебя подтверждение / pin.

## GATT (LE-attribute операции)

```
menu gatt                    # перейти в подменю
list-attributes AA:BB:..
select-attribute 0xNNNN      # выбрать handle
attribute-info               # описание
read                         # прочитать value
write 0x01 0x02 0x03         # записать
notify on                    # включить notifications
notify off
acquire-write                # перевести в socket-mode (write)
acquire-notify               # notifications через socket
```

## Advertising (когда твой Linux выступает peripheral'ом)

```
menu advertise
uuids 180D 180F              # advertise эти services
manufacturer 0xFFFF 0x01 0x02
service 0x180F 0x40           # service data
solicit-uuids 1813
clear                         # очистить config
back

advertise on                  # начать
advertise off
```

## Mgmt-уровень из bluetoothctl

```
menu mgmt
power-cycle
get-info
set-le on / off
set-bredr on / off
set-secure-conn on
back
```

## Скриптовое использование

```bash
echo -e "power on\nagent on\ndefault-agent\npair AA:BB:CC:DD:EE:FF\nquit" | bluetoothctl
# или через --
bluetoothctl -- info AA:BB:CC:DD:EE:FF
```

Лучше для скриптов — D-Bus напрямую (см. cheatsheets/dbus-bluez.md).

## Tab-completion и помощь

В интерактивном режиме TAB-completion работает на адресах, UUID, командах. `help` — список команд, `help <cmd>` — детали.

## Tips

- При проблемах: вначале `power off; power on`.
- `version` — показывает версию BlueZ.
- `system-alias` — alias-имя контроллера.
- В output bluetoothctl `[NEW]/[DEL]/[CHG]` — D-Bus signals от bluetoothd.

## Сравнение с другими

- **bluetoothctl** — top-level, через D-Bus. Удобно для human.
- **btmgmt** — mgmt-сокет напрямую, ниже на уровень. Не зависит от bluetoothd для большинства команд (есть exclusive mode). Удобно для скриптов и низкого уровня.
- **hcitool**, **hciconfig** — устаревшие, через ioctl. _Не использовать в новых скриптах._
- **rfcomm**, **sdptool** — тоже legacy.

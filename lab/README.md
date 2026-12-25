# Виртуальный стенд

Два виртуальных Bluetooth-контроллера в виртуальной машине: ядро Debian, `bluetoothd` и `btvirt` из BlueZ. Контроллеры видят друг друга, как два компьютера рядом. Свой адаптер и `bluetoothd` хоста стенд не трогает, поэтому подходит для экспериментов с `HCI_CHANNEL_USER`, остановкой демона и загрузкой модулей.

Нужен Linux на x86-64 с Docker. С `/dev/kvm` ВМ загружается за несколько секунд, без него — за минуты. Первая сборка образа занимает несколько минут, образ — около 900 МБ.

```bash
lab/run.sh                                   # оболочка внутри ВМ
lab/run.sh bash check/lab.sh                 # проверить шаблоны курса
lab/run.sh bash check/lab.sh le              # только часть: core, le или privacy
lab/run.sh lab/record.sh                     # перезаписать samples/
```

Внутри ВМ курс лежит в `/course` и доступен на запись, Python с `dbus-fast` и `bleak` — `/opt/venv/bin/python3`.

```bash
. lab/env.sh                                 # ADDR0, ADDR1, PY
btmon &                                      # всё, что происходит на обоих адаптерах
$PY templates/gatt-server-skeleton.py hci1 &
$PY templates/advertise.py hci1 &
$PY templates/gatt-client-skeleton.py $ADDR1 hci0
```

## Что можно пройти без железа

| Модуль | На стенде | Только с железом |
|---|---|---|
| 02 HCI | все проекты | вендорные команды |
| 03 BlueZ | D-Bus, агент, mgmt | — |
| 04 L2CAP, SCO | L2CAP, LE CoC, RFCOMM | звук через SCO |
| 05 LE и GATT | сканер, реклама, клиент, сервер, маяки, параметры соединения, privacy, кэш, EATT | проверка с телефоном, RSSI, фильтры сканирования, PHY, Data Length, замер скорости |
| 06 HID | uhid | клавиатуры, HOGP с телефоном |
| 08 Драйверы | свой драйвер (project-23) | `btusb`, загрузка firmware |

Модули 07 и 09 требуют настоящих устройств. Проверка `check/lab.sh` покрывает шаблоны, raw HCI scan (проект 04), RFCOMM с мостом на pty (проект 10), маяки (12), сырой ATT (13), параметры соединения (31), доступ и приватность (32), кэш GATT (33) и загрузку драйвера.

## Особенности

- Номера hciN и адреса `btvirt` назначает сам, поэтому сценарии читают их через `hciconfig`.
- `btmgmt` без терминала зависает: в скриптах используй `hciconfig`, `bluetoothctl` или D-Bus.
- `btvirt` мягче настоящего контроллера: не проверяет маску событий и не возвращает `Command Disallowed`, когда смешаны legacy- и extended-команды.
- `LE_Set_PHY`, `LE_Read_PHY` и `LE_Set_Data_Length` `btvirt` не поддерживает: `Unknown HCI Command`. Скорость передачи на стенде показывает работу процессора, а не радио.
- Обе стороны обслуживает один `bluetoothd`. Если подтверждение pairing нужно обеим сразу, один агент не справится: зарегистрируй двух в разных соединениях D-Bus, как в [check/gatt-access.py](../check/gatt-access.py).
- Filter Accept List `btvirt` принимает, но не применяет.
- `bleak` иногда рвёт связь сразу после подключения: BlueZ отвечает на `Connect()` раньше, чем сообщает `Connected=True`. Повтори подключение, как в [check/ble.py](../check/ble.py).
- Логи: `/tmp/bluetoothd.log`, `/tmp/btvirt.log`.
- Изменения вне `/course` пропадают после выхода.

| Файл | Где выполняется | Назначение |
|---|---|---|
| [run.sh](run.sh) | хост | собирает образ, запускает контейнер |
| [boot.sh](boot.sh) | контейнер | загружает ВМ, возвращает код команды |
| [up.sh](up.sh) | ВМ | D-Bus, `btvirt`, `bluetoothd` |
| [env.sh](env.sh) | ВМ | адреса адаптеров, сброс pairing |
| [pair.py](pair.py) | ВМ | pairing hci0 с hci1 |
| [record.sh](record.sh) | ВМ | запись трасс |

# Warmup — Модуль 03

## 1. Карта D-Bus объектов

```bash
busctl tree org.bluez
```

Объясни: что есть `/org/bluez`, что есть `/org/bluez/hci0`, что есть `/org/bluez/hci0/dev_*`.

## 2. Introspect adapter

```bash
busctl introspect org.bluez /org/bluez/hci0
```

Сколько интерфейсов экспортирует объект? Назови все методы `Adapter1`.

## 3. Свойства как сигналы

```bash
busctl monitor org.bluez &
bluetoothctl power off
bluetoothctl power on
# смотри, какие PropertiesChanged signals прилетают
sudo kill %1
```

## 4. Прочесть свойство

```bash
busctl get-property org.bluez /org/bluez/hci0 org.bluez.Adapter1 Name
busctl get-property org.bluez /org/bluez/hci0 org.bluez.Adapter1 Powered
```

## 5. Вызвать метод

```bash
busctl call org.bluez /org/bluez/hci0 org.bluez.Adapter1 StartDiscovery
sleep 5
busctl call org.bluez /org/bluez/hci0 org.bluez.Adapter1 StopDiscovery
```

`busctl monitor` параллельно покажет, какие сигналы PropertiesChanged генерируются.

## 6. Тур по `doc/` BlueZ

```bash
ls ~/src/bluez/doc/
less ~/src/bluez/doc/org.bluez.Adapter.rst
less ~/src/bluez/doc/org.bluez.Device.rst
less ~/src/bluez/doc/org.bluez.GattCharacteristic.rst
less ~/src/bluez/doc/org.bluez.Agent.rst
less ~/src/bluez/doc/org.bluez.LEAdvertisement.rst
```

(в старых версиях BlueZ — `adapter-api.txt`, `device-api.txt` и т.д.)

Прочти как минимум первые два — они короткие и фундаментальные.

## 7. Главный loop bluetoothd

```bash
less ~/src/bluez/src/main.c
```

Найди `mainloop_run_with_signal`. Под ней glib-event-loop (`src/shared/mainloop-glib.c`). Все callback'и — на нём.

## Готов?

Идём в [project-06-dbus-tour.md](project-06-dbus-tour.md).

# Проект 00 — Сборка BT-лаборатории

## Цель

Получить полностью работоспособное окружение: контроллер виден, `bluetoothd` запущен, `btmon` пишет, инструменты установлены, репозитории BlueZ и kernel — клонированы.

## Что вы изучите

- Где живёт BlueZ в системе.
- Как ядро видит BT-контроллер (`/sys/class/bluetooth/`, `/sys/bus/usb/devices/*`).
- Как читается `linux-firmware` для BT-чипов.
- Зачем понадобятся kernel sources и BlueZ sources в виде клонов рядом.

## Окружение

- Ubuntu 24.04 / Debian 12 / Fedora 40 / Arch — на твой выбор.
- Минимум 8 GB RAM, 20 GB места.

## Этапы

1. **Установка стека.**
   ```bash
   # Debian/Ubuntu
   sudo apt install bluez bluez-tools bluez-hcidump bluez-obexd \
        libbluetooth-dev libdbus-1-dev libreadline-dev libudev-dev libical-dev \
        libdbus-glib-1-dev libasound2-dev libsbc-dev libldac-dev \
        wireshark tshark \
        build-essential pkg-config autoconf automake libtool \
        python3-dbus python3-gi python3-venv
   # Debian: firmware лежит в non-free-firmware; в Ubuntu всё уже в пакете linux-firmware
   sudo apt install firmware-realtek firmware-iwlwifi firmware-misc-nonfree
   # системный pip закрыт (PEP 668), поэтому venv
   python3 -m venv ~/lab/bt/.venv && . ~/lab/bt/.venv/bin/activate
   pip install dbus-next bleak
   ```
2. **PipeWire (для аудио).**
   ```bash
   sudo apt install pipewire pipewire-pulse pipewire-audio-client-libraries \
        wireplumber libspa-0.2-bluetooth
   systemctl --user enable --now pipewire pipewire-pulse wireplumber
   ```
3. **Клонировать BlueZ.**
   ```bash
   mkdir -p ~/src && cd ~/src
   git clone https://git.kernel.org/pub/scm/bluetooth/bluez.git
   cd bluez
   git log --oneline -20
   ```
   Не собирай пока — нужны только исходники для чтения и для `doc/`.
4. **Клонировать kernel (минимум `net/bluetooth/` и `drivers/bluetooth/`).**
   ```bash
   cd ~/src
   git clone --depth 1 --filter=blob:none --sparse \
       https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git
   cd linux
   git sparse-checkout add net/bluetooth drivers/bluetooth include/net/bluetooth \
       Documentation/hid samples/uhid samples/bpf
   ```
5. **Проверь, что BT работает.**
   ```bash
   sudo systemctl restart bluetooth
   sudo btmon &
   bluetoothctl
   > power on
   > scan on
   # после 10 сек:
   > scan off
   > devices
   > quit
   sudo kill %1   # btmon
   ```
6. **Зафиксируй baseline в `lab-notes/`.**
   ```bash
   mkdir -p ~/lab/bt/notes
   cd ~/lab/bt/notes
   uname -a > kernel.txt
   bluetoothd --version > bluez-version.txt
   hciconfig -a > hci-info.txt
   btmgmt info > mgmt-info.txt 2>&1
   lsusb > usb.txt
   dmesg | grep -iE 'bluetooth|hci|btusb' > dmesg-bt.txt
   ```
7. **Tools проверка.**
   - `wireshark` запускается, видит `bluetooth-monitor` interface.
   - `tshark -D` показывает `bluetooth-monitor`.
   - `pip show dbus-next bleak | grep -E "Name|Version"` (в активном venv).

## Критерии успеха

- `hciconfig -a` показывает `UP RUNNING`.
- `bluetoothctl show` отображает контроллер с правильным BD_ADDR.
- `sudo btmon -w /tmp/t.snoop` записывает файл, который потом open'ится Wireshark'ом.
- Pair хотя бы одно устройство (наушники / мышь) через `bluetoothctl pair ...`.
- Все 4 cheatsheet-команды (`bluetoothctl`, `btmgmt`, `btmon`, `busctl tree org.bluez`) работают.

## Расширения

- Поставь `bluetuith` — TUI-фронтенд: написан на Go, скачай release с https://github.com/bluetuith-org/bluetuith.
- Создай systemd-user-service, который при login запускает `btmon -w /tmp/bt-$(date +%F).snoop`.
- Купи / достань второй BT-контроллер другого вендора.

## Ресурсы

- BlueZ readme в clone'не.
- `net/bluetooth/` и `drivers/bluetooth/` в kernel source (отдельного каталога документации по Bluetooth в ядре нет).
- Cheatsheets курса.

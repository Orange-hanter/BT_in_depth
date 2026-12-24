# Warmup — Модуль 00

## 1. Что уже есть

```bash
hciconfig -a 2>/dev/null || echo "BlueZ tools отсутствуют"
lsusb | grep -i blue 2>/dev/null
ls /sys/class/bluetooth/ 2>/dev/null
rfkill list bluetooth
dmesg | grep -iE 'bluetooth|btusb|hci_uart' | tail -20
```

Если `hciconfig` нет — отсутствует `bluez`. Поставь:

```bash
sudo apt install bluez bluez-tools bluez-hcidump
# или Fedora/Arch:
sudo dnf install bluez bluez-tools
sudo pacman -S bluez bluez-utils
```

## 2. Идентификация чипсета

```bash
# USB:
lsusb -v 2>/dev/null | grep -A 5 -i bluetooth | head -30

# UART (Pi, SoC):
ls /sys/class/tty/ | grep -i serial
cat /proc/device-tree/serial*/bluetooth/compatible 2>/dev/null
```

Запиши свой(и) BT-контроллер(ы) в `lab-notes/hw.md`. Сохрани `idVendor:idProduct`.

## 3. Версия стека

```bash
bluetoothd --version
bluetoothctl version
btmgmt --version 2>/dev/null || echo "btmgmt отсутствует"
btmon --version
hcitool --version 2>/dev/null  # legacy — ОК если нет
```

## 4. Запуск bluetoothd

```bash
systemctl status bluetooth
sudo systemctl enable --now bluetooth
journalctl -u bluetooth -b | tail
```

## 5. Первый «hi»

```bash
bluetoothctl
# в shell:
list                                 # должен быть hci0
power on
agent on
default-agent
scan on
# подожди 10 сек, смотри устройства
scan off
quit
```

## 6. Окружение для C-разработки

```bash
sudo apt install build-essential libbluetooth-dev libdbus-1-dev pkg-config
# проверь:
pkg-config --modversion bluez
pkg-config --modversion dbus-1
```

Для Python:

```bash
python3 -m venv ~/lab/bt/.venv && . ~/lab/bt/.venv/bin/activate
pip install dbus-next bleak
```

## 7. Tools для будущего

```bash
sudo apt install wireshark tshark
# дай user'у права capture (logout/login потом):
sudo usermod -aG wireshark $USER

# udev rules для bluetooth-monitor capture без root (опционально):
sudo setcap 'cap_net_raw,cap_net_admin+eip' /usr/bin/dumpcap
```

## Если хочется глубже сейчас

- Прочти Bluetooth Core 5.4 Volume 1 Part A («Architecture») — ~30 страниц. Это вся карта стека.
- Прочти BlueZ README на git.kernel.org/pub/scm/bluetooth/bluez.git.

## Готов?

Идём в [project-00-lab.md](project-00-lab.md).

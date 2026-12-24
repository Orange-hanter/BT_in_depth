#!/bin/bash
# Внутри ВМ: D-Bus, два виртуальных контроллера (hci0, hci1) и bluetoothd.
set -eu
modprobe -a bluetooth rfcomm hci_vhci uhid
mount -t debugfs none /sys/kernel/debug 2>/dev/null || true
mkdir -p /run/dbus /var/lib/bluetooth
dbus-daemon --system --fork
# setsid: Ctrl-C в оболочке не должен останавливать стенд
setsid btvirt -l2 >/tmp/btvirt.log 2>&1 </dev/null &
for _ in $(seq 50); do [ -e /sys/class/bluetooth/hci1 ] && break; sleep 0.1; done
[ -e /sys/class/bluetooth/hci1 ] || { echo "lab: виртуальные контроллеры не появились" >&2; exit 1; }
setsid /usr/libexec/bluetooth/bluetoothd -n >/tmp/bluetoothd.log 2>&1 </dev/null &
for _ in $(seq 100); do
    [ "$(bluetoothctl list 2>/dev/null </dev/null | grep -c '^Controller')" = 2 ] && break; sleep 0.1
done
for h in hci0 hci1; do hciconfig $h | awk -v h=$h '/BD Address/{print "lab:", h, $3}'; done

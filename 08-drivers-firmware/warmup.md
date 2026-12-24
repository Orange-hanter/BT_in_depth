# Warmup — Модуль 08

## 1. Какие BT-модули у тебя

```bash
lsmod | grep -iE 'btusb|hci_uart|bt[a-z]+'
# например:
# btusb     btintel   btbcm   btrtl   btqca   btmtk
```

`btusb` — главный. Vendor-specific (`btintel`, etc.) подгружаются как зависимости.

## 2. Какие firmware files используются

```bash
ls /lib/firmware/intel/ 2>/dev/null
ls /lib/firmware/rtl_bt/ 2>/dev/null
ls /lib/firmware/qca/ 2>/dev/null
ls /lib/firmware/brcm/ 2>/dev/null
ls /lib/firmware/mediatek/ 2>/dev/null
```

## 3. Какие были загружены при boot

```bash
dmesg | grep -iE 'firmware.*(bluetooth|hci|bt)' | tail -20
dmesg | grep -iE 'btusb|btintel|btrtl|btbcm|btqca|btmtk' | tail -20
```

Найди строки вида:
- `Bluetooth: hci0: Found device firmware: intel/ibt-0040-0041.sfi`
- `Bluetooth: hci0: Firmware loaded in N usecs`

## 4. Включить dyndbg для btusb

```bash
sudo sh -c 'echo "module btusb +p" > /sys/kernel/debug/dynamic_debug/control'
sudo sh -c 'echo "module btintel +p" > /sys/kernel/debug/dynamic_debug/control'
# теперь повтори:
sudo modprobe -r btusb
sudo modprobe btusb
dmesg | tail -50
```

Увидишь все debug-сообщения. Сами HCI-команды и события при init смотри в `btmon`.

## 5. /sys/class/bluetooth/

```bash
ls /sys/class/bluetooth/hci0/
cat /sys/class/bluetooth/hci0/manufacturer
cat /sys/class/bluetooth/hci0/idVendor 2>/dev/null
```

## 6. debugfs

```bash
ls /sys/kernel/debug/bluetooth/hci0/
# если CONFIG_DEBUG_FS=y
```

Тут видны registered keys, conn parameters, internal state.

## 7. lsusb на BT-донгл (если USB)

```bash
sudo lsusb -v -s <bus>:<dev>
```

Endpoint'ы и descriptors — увидишь interrupt endpoint для HCI events, пару bulk для ACL и isochronous для SCO. Команды идут через control endpoint.

## 8. Чтение vendor-helper модуля

```bash
less ~/src/linux/drivers/bluetooth/btintel.c | head -100
less ~/src/linux/drivers/bluetooth/btusb.c | head -100
```

Найди `static const struct usb_device_id btusb_table[]` — все известные USB-ID.

## Готов?

Идём в [project-21-btusb-debug.md](project-21-btusb-debug.md).

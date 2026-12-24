# Проект 21 — `btusb` tracing и chipset identification

## Цель

Полностью расшифровать инициализацию BT-контроллера от `modprobe btusb` до «UP RUNNING». Понять, какие команды vendor-specific шлются, как Linux идентифицирует чип, и где firmware подгружается.

## Что вы изучите

- USB protocol основы для BT: control для команд, interrupt для событий, bulk для ACL, isochronous для SCO.
- `btusb_setup_*` функции в drivers/bluetooth/btusb.c.
- vendor quirks tables: `usb_device_id` + flags.
- `usbmon` для USB-уровневого tracing'а.
- `btattach` и `hci_uart`, если транспорт UART.

## Этапы

### 1. USB-уровень

```bash
sudo modprobe usbmon
sudo cat /sys/kernel/debug/usb/usbmon/Xu > /tmp/usb.log &
# реинициализация
sudo modprobe -r btusb
sudo modprobe btusb
sleep 3
sudo kill %1
```

`X` в `Xu` — номер шины USB (из `lsusb`). Формат документирован: https://www.kernel.org/doc/Documentation/usb/usbmon.txt

Альтернатива: Wireshark `usbmonX` interface.

### 2. HCI-уровень

```bash
sudo btmon -w init.snoop &
sudo modprobe -r btusb
sudo modprobe btusb
sleep 5
sudo kill %1
btmon -r init.snoop | less
```

Найди:

1. **HCI_Reset** (0x0c03) — обычно первая.
2. **Read_Local_Version** — host узнаёт версию.
3. Vendor-specific:
   - Intel: `Intel_Read_Version` (OGF=0x3F OCF=0x0005), `Intel_Read_Boot_Params` (OCF=0x000D), `Intel_Secure_Send` (OCF=0x0009, передача firmware), `Intel_Reset` (OCF=0x0001), `Intel_Write_DDC` (OCF=0x008B).
   - Realtek: `RTK_Read_ROM_Version` (OGF=0x3F OCF=0x006D), `RTK_Download_FW` (OCF=0x0020).
   - Broadcom: `Download_Minidriver` (OGF=0x3F OCF=0x002E), затем команды из `.hcd`: `Write_RAM` (OCF=0x004C) и `Launch_RAM` (OCF=0x004E).
4. **Firmware download** — обычно через серию vendor-specific commands, передающих firmware-blob кусками.
5. **HCI_Reset** опять (после firmware).
6. **Read_Local_Version** опять (firmware теперь активен, версия другая).
7. Стандартные `Set_Event_Mask`, `LE_Set_Event_Mask`, `LE_Read_Buffer_Size`, etc.

### 3. Identification

Запиши все vendor-команды и их параметры. Сопоставь с `drivers/bluetooth/btintel.c` (или Realtek/Broadcom):

```bash
grep "BT_DBG\|bt_dev_info" ~/src/linux/drivers/bluetooth/btintel.c | head
```

Какое имя firmware file'а используется? Это видно из `dmesg`.

### 4. Quirks

```bash
grep -A 3 "<your usb-id>" ~/src/linux/drivers/bluetooth/btusb.c
```

Например для Intel:

```c
{ USB_DEVICE(0x8087, 0x0036), .driver_info = BTUSB_INTEL_COMBINED },
```

Каждый flag (BTUSB_INTEL_*, BTUSB_REALTEK, BTUSB_QCA_ROME, etc.) включает специфический setup path.

### 5. Force-load конкретный firmware

Для тестов: подложи свой firmware blob (например, downloaded older или newer):

```bash
sudo cp /tmp/my-fw.sfi /lib/firmware/intel/ibt-0040-0041.sfi
sudo modprobe -r btusb && sudo modprobe btusb
```

Можешь проверить, как меняется поведение.

⚠ Только для эксперимента. Backup сначала.

### 6. UART-транспорт (Pi, SoC)

Если у тебя UART-BT:

```bash
sudo btattach -B /dev/ttyAMA0 -P bcm -S 115200 -N &
sudo btmon
```

`btmon` получает пакеты от ядра, уже после разбора H4, и работает с UART так же, как с USB. Байты самого H4 на проводе видны только логическим анализатором. На Raspberry Pi OS адаптер обычно поднимает ядро по device tree, и `btattach` не нужен.

## Критерии успеха

- Знаешь, какие vendor-команды Linux шлёт _твоему_ конкретному контроллеру.
- Идентифицировал имя firmware файла.
- Понимаешь, где в `drivers/bluetooth/` живёт init для твоего chipset'а.
- Можешь объяснить любой dmesg-warning при загрузке модулей.

## Расширения

- Воспроизведи инициализацию в user-space: своя программа открывает `HCI_CHANNEL_USER` (модуль 03), шлёт ту же vendor-последовательность, успешно init'ует контроллер без kernel-side btusb.
- Проверь, что произойдёт, если перевернуть один байт firmware'а (corrupt). Какая ошибка в dmesg?

## Ресурсы

- `drivers/bluetooth/btusb.c` — самый важный файл.
- `drivers/bluetooth/btintel.c`, `btrtl.c`, `btbcm.c`, `btqca.c`, `btmtk.c`.
- Linux Plumbers talks Marcel Holtmann.

# Capstone 30 — Reverse + написать драйвер для vendor-устройства

## Цель

Возьми BT-USB-донгл (особенно ноутбучный встроенный) или экзотическое BT-устройство, у которого _нет_ поддержки в Linux. Полностью реверс протокол инициализации, ну и напиши kernel-driver для него.

## Что вы изучите

- USB / UART protocol RE для BT.
- Vendor-specific HCI commands extraction (анализ Windows-driver).
- Firmware blob extraction.
- Kernel driver writing с realtime constraints.
- Submit upstream через linux-bluetooth.

## Подбор target

**Идеальный candidate:**
- USB BT-донгл известного производителя, с Windows-only driver.
- Дешёвый ($10-50).
- _Твой_ собственный.

**Реалистичный:**
- Часто USB BT уже поддерживается. Сложнее найти non-supported.
- Альтернатива: новый chipset, на котором ещё нет official Linux support.
- Или: внутренний UART-BT в каком-то SoC (Raspberry Pi alternative board).

## Этапы

### 1. Анализ под Windows

Запусти Windows VM с проброшенным USB. Установи vendor driver.

a) **USB-уровень трасса**:
- Wireshark с USBPcap.
- Запись инициализации: connect device, observe traffic.
- Сохрани `.pcapng`.

b) **HCI-уровень трасса**:
- В Windows hcitrace.exe (Microsoft Bluetooth ETL).
- Или используй btETL parsers.

### 2. Identify

Запиши `usb_device_id` (`lsusb` или DeviceManager). Это идёт в kernel-таблицу.

### 3. RE-инициализации

Разбери:
- Какие vendor-specific HCI commands шлются?
- Какие firmware blob'ы передаются?
- В каком порядке?
- Структура blob'ов?

Сравни со known vendor patterns (Intel/Realtek/Broadcom). Иногда новый chip — просто новая ревизия известного семейства.

### 4. Firmware extraction

Driver под Windows содержит firmware (часто как .bin в Driver Package, или embedded в .sys).

```bash
unzip <vendor-driver.zip>
strings <driver.sys> | grep -iE 'firmware|bin|fw'
# извлеки .bin через 7zip / cabextract / unzip
```

### 5. Skeleton kernel driver

Базируйся на ближайшем существующем helper'е (btrtl, btintel). Скопируй файл с новой иконкой:

```c
// drivers/bluetooth/btnewchip.c
#include <linux/firmware.h>
#include <net/bluetooth/bluetooth.h>
#include <net/bluetooth/hci_core.h>

int btnewchip_setup(struct hci_dev *hdev)
{
    // 1. Send vendor command to read version
    // 2. Based on version, choose firmware file
    // 3. Load firmware via request_firmware()
    // 4. Send firmware in chunks via vendor HCI command
    // 5. Send "firmware applied, reset" command
    // 6. Wait for ready event
    return 0;
}
```

### 6. Integrate in `btusb`

В `drivers/bluetooth/btusb.c`:

```c
{ USB_DEVICE(VID, PID), .driver_info = BTUSB_NEWCHIP },
```

```c
// в btusb_probe или setup:
if (id->driver_info & BTUSB_NEWCHIP) {
    hdev->setup = btnewchip_setup;
    // ...
}
```

### 7. Firmware blob → linux-firmware

Положи extracted firmware в `/lib/firmware/newchip/foo.bin`.

⚠ Если ты публикуешь — нужно разрешение vendor'а на distribution. linux-firmware принимает только redistributable firmware.

### 8. Тестирование

```bash
make modules
sudo insmod drivers/bluetooth/btnewchip.ko
sudo insmod drivers/bluetooth/btusb.ko
```

`dmesg` — должны увидеть init logs. `hciconfig -a` — должен показать new controller.

`btmon -w init.snoop` пока модуль init'уется. Сравни с Windows-trace — должно совпадать.

### 9. End-to-end тест

После init — попробуй pair, connect, communicate. Все три уровня (HCI, L2CAP, GATT) должны работать.

### 10. Submit upstream

Если работает:
- Clean code per kernel style.
- Reproducible build.
- Test plan.
- `git format-patch` series.
- `git send-email` на `linux-bluetooth@vger.kernel.org`.

Будет review, наверняка merging возьмёт месяцы. Это норма.

## Критерии успеха

- Device инициализируется на Linux.
- Pair с любым phone'ом работает.
- Driver чистый, передан upstream (или хотя бы как RFC patch).

## Расширения

- Add LE Audio support (если chipset поддерживает).
- Write performance benchmarks vs Windows driver.
- Reverse vendor-specific HCI commands после init — может найдешь interesting features.

## ⚠ Этика и license

- Reverse engineering для interoperability обычно legal.
- Distribute extracted firmware — нужно разрешение.
- Submitted patch с extracted firmware — обычно отклоняется без vendor permission. Чисто driver code — OK.

## Применение

Большая часть Linux BT driver'ов сделана именно так — кто-то реверснул и contributed. Bluetooth-сообщество приветствует new drivers.

## Ресурсы

- Kernel `Documentation/process/submitting-patches.rst`.
- `Documentation/admin-guide/devices.txt`.
- Existing btintel/btrtl/btbcm как образец.
- Linux Plumbers, ELC talks про BT drivers.

# Проект 22 — Firmware: extract, analyze, replace

## Цель

Извлечь firmware-blob для твоего BT-чипа из linux-firmware repo, проанализировать структуру, попробовать заменить новой версией. Это даёт понимание, как vendor поставляет firmware и как Linux ему доверяет.

## Что вы изучите

- Формат firmware: Intel SFI/DDC, Realtek FW+config, Broadcom HCD, Qualcomm NVM+RAMPATCH.
- Сигнатура и validation: ECDSA подпись firmware (Intel) — почему нельзя «просто patch».
- linux-firmware repo: как обновляется, кто maintains.
- Vendor patch scripts для UART-BT (Cypress/Broadcom .hcd patches).

## Этапы

### 1. Идентификация firmware

`dmesg` после `modprobe btusb`:

```
Bluetooth: hci0: Found device firmware: intel/ibt-0040-0041.sfi
Bluetooth: hci0: Found device DDC: intel/ibt-0040-0041.ddc
```

Запиши имена файлов.

### 2. Извлеки из linux-firmware

```bash
git clone --depth 1 https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git
cp linux-firmware/intel/ibt-0040-0041.sfi /tmp/
```

### 3. Структура файла

```bash
hexdump -C /tmp/ibt-0040-0041.sfi | head -50
```

Для Intel SFI:
- Magic «$SFI».
- Header с version, hash, signature.
- TLV-cекции: code, data, sig.

Для Realtek:
```bash
ls /lib/firmware/rtl_bt/rtl8761bu_fw.bin
ls /lib/firmware/rtl_bt/rtl8761bu_config.bin
```
Два файла: FW + config. Концатенируются перед загрузкой.

Для Broadcom (.hcd):
```bash
# структура: серия HCI commands в transmit-формате
# Можешь декодировать как H4 stream'ом
```

### 4. Декодирование Intel SFI

```python
import struct

with open("ibt-0040-0041.sfi", "rb") as f:
    data = f.read()

# Header: 8 bytes "$SFI" + что-то
print(data[:64].hex())
# дальше TLV: type(1) + len(varint?) + value
# точная структура — см. drivers/bluetooth/btintel.c:btintel_send_intel_reset (для Boot mode)
# или drivers/bluetooth/btintel.c:btintel_load_image_set
```

Сравни структуру с тем, что btintel.c посылает в controller.

### 5. Reverse через linux source

```bash
grep -A 20 "btintel_setup_combined" ~/src/linux/drivers/bluetooth/btintel.c
```

Найди, какие vendor-HCI commands шлются при load'е каждой секции.

### 6. Замена firmware

⚠ ВНИМАНИЕ: Может «окирпичить» контроллер. Backup сначала.

```bash
sudo cp /lib/firmware/intel/ibt-0040-0041.sfi /tmp/backup.sfi
# подменим:
sudo cp /tmp/my-newer-fw.sfi /lib/firmware/intel/ibt-0040-0041.sfi
sudo modprobe -r btusb && sudo modprobe btusb
dmesg | tail -10
```

Что произойдёт:
- Если firmware подписан правильно и compatible — load успешен.
- Если подпись invalid — Intel chip отвергнет.
- Если структура неправильная — load failed.

### 7. Поиск в production-источниках

Intel: https://www.intel.com/content/www/us/en/support/articles/000005511/wireless.html
Realtek: обычно community-обновляется.
Broadcom: https://github.com/winterheart/broadcom-bt-firmware (legacy).

## Критерии успеха

- Знаешь имя и расположение firmware своего контроллера.
- Понимаешь high-level структуру файла.
- Знаешь, как Linux load'ит firmware (vendor-команды).
- Backup + restore работают.

## Расширения

- Compile linux-firmware из исходников для своего чипа (если open-source).
- Анализ изменений между двумя версиями firmware (binary diff).
- Поищи vendor-specific HCI commands, которые firmware exposes в production (BLE Audio support, например, может быть «hidden behind» vendor command).

## Безопасность

- Не публикуй patched firmware: vendor-license может запрещать.
- Не trust'и random firmware «с интернета».
- Подпись Intel firmware = ECDSA-P384. Без приватного ключа Intel нельзя сделать собственный.

## Ресурсы

- linux-firmware repo.
- `drivers/bluetooth/btintel.c`, `btrtl.c`, etc.
- InternalBlue (для Broadcom) — глубокое погружение в firmware patching.
- Mantz et al., «InternalBlue: Bluetooth Binary Patching and Experimentation Framework» (paper).

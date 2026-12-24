# Проект 26 — Извлечение firmware из BT-контроллера

## Цель

Получить runtime-копию firmware своего BT-чипа. Это полезно для:
- Сравнения с public linux-firmware (есть ли что-то спрятанное).
- Reverse vendor-specific HCI commands.
- Security research.
- Понимания, что _на самом деле_ исполняется.

## Что вы изучите

- Vendor read-memory HCI commands (Broadcom `Read_RAM` и аналоги).
- InternalBlue framework и его возможности.
- Базовый ARM7/Cortex reverse в Ghidra/IDA для firmware.
- Структуру patch-RAM (Broadcom): firmware = ROM + RAM patches.

## Чипсеты

Best для study:
- **Broadcom BCM43xx**: открыт благодаря InternalBlue.
- **Realtek RTL8761**: некоторые dump'ы публичны.
- **CSR**: legacy, через `csrtool`.

Closed:
- **Intel Bluetooth**: firmware подписан, публичного способа снять dump нет.
- **Qualcomm**: NDA-protected, исследование сложно.

## Этапы (Broadcom, через InternalBlue)

### 1. Установка InternalBlue

```bash
git clone https://github.com/seemoo-lab/internalblue
cd internalblue
pip install -e .
```

Требования: Linux + Broadcom BT (например, Raspberry Pi).

### 2. Connect

```bash
sudo internalblue
> connect
# выбери hci device
```

### 3. Read memory

```
> hexdump -l 0x100 0x00000000
```

Прочесть ROM/RAM по адресу. Для Broadcom — обычно начало ROM по 0x00000000.

### 4. Сохранение dump'а

```
> dumpmem -f /tmp/rom.bin
```

Может занять минуты — каждый read это HCI vendor command.

### 5. Анализ в Ghidra

- Открой `rom.bin` как ARM7/Cortex-M binary.
- Найди HCI command handlers (по строкам, signature, etc.).
- Найди LE Link Layer state machine.

### 6. Patch (только для своего)

InternalBlue умеет patch RAM в runtime:

```
> writemem --hex 0x12345 aabbcc
```

Можно изменить поведение controller'а на лету. Не сохранится при reboot, но достаточно для эксперимента.

## Этапы (Intel)

Intel firmware подписан, команды чтения памяти в открытом драйвере нет. Доступно изучение файлов из `linux-firmware` (project-22): `.sfi` — код, `.ddc` — параметры, которые драйвер пишет командой `0xFC8B`.

## Этапы (Realtek)

```bash
# vendor command: RTK_Read_FW_Version, RTK_Read_ROM_Version
# полный dump — обычно невозможен без exploit'а
```

## ⚠ Безопасность

- Не публикуй extracted firmware — vendor license запрещает.
- Не используй знания для модификации production контроллеров.
- DMCA exception для security research: уточни в своей юрисдикции.

## Критерии успеха

- Понимаешь, как работает читка memory.
- (Если Broadcom) Имеешь полный dump ROM/RAM в файле.
- (Если Intel/Realtek) Имеешь partial — что мог получить.
- В Ghidra нашёл хотя бы 3 функции (LL state, HCI dispatcher, encryption setup).

## Расширения

- Найди undocumented vendor HCI command, посылая random OCF в OGF=0x3F и анализируя ответы.
- Сделай fuzzer: random vendor commands, смотри какие отзывы.
- (Advanced) Patch ROM-таблицу channel hopping чтобы channel-jam'ить.

## Ресурсы

- InternalBlue paper и repo.
- Mantz et al., «InternalBlue – Bluetooth Binary Patching and Experimentation Framework» (MobiSys 2019).
- Ghidra (NSA tool).
- frankenstein project (LE fuzzing).

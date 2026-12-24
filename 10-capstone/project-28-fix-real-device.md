# Capstone 28 — Починить реальное устройство

## Цель

Возьми _свою_ конкретную BT-боль (клавиатура отваливается, наушники с aptX не работают, мышка лагает, headphones quality плохое после suspend). Доведи до root cause и патча, или хотя бы документированного workaround.

## Что вы изучите

- Систематический debugging от симптома к code.
- Чтение Linux source: `net/bluetooth/`, `drivers/bluetooth/`, `profiles/`.
- Submitting bug-reports на `linux-bluetooth` mailing list.
- Kernel patch workflow: `git format-patch`, `checkpatch.pl`, `send-email`.
- Reproducer minimization.

## Этапы

### 1. Воспроизведи bug

Сделай минимальный reproducer:
- Точное состояние стека (kernel, BlueZ, PipeWire).
- Точная последовательность действий.
- Точный момент failure.
- Параллельный `btmon -w` репродьюсер-сессии.

### 2. Bisect

Если bug появился после update:
- Знаешь ли ты, когда последний раз работало?
- `apt-cache madison <package>` чтобы downgrade.
- Если регрессия в kernel — `git bisect` (требует сборки множества версий).

### 3. Локализация

Это всё ещё bluetoothd? PipeWire? Kernel? Firmware?

Метод исключения:
- Останови `bluetoothd`, повтори чисто через mgmt. Если работает — bug в bluetoothd.
- Останови PipeWire, повтори. Если работает — bug в PipeWire.
- Замени контроллер, повтори. Если работает на другом — bug в firmware/quirks.

### 4. Поиск в community

```
linux-bluetooth mailing list (lore.kernel.org)
github.com BlueZ issues (если есть)
freedesktop.org PipeWire issues
ubuntu/fedora bugtrackers
arch wiki
```

Часто кто-то уже описал. Иногда есть patch, который ещё не принят в mainline.

### 5. Исправление

Варианты:

**a) Workaround в config'е:**
- `/etc/bluetooth/main.conf` tweaks (Privacy, FastConnectable, ControllerMode, AutoEnable).
- PipeWire conf changes.
- systemd-sleep hooks.

**b) Quirk в `btusb`:**
В `drivers/bluetooth/btusb.c` — добавь свой USB-ID с правильным flag, пересобери kernel.

```c
{ USB_DEVICE(0x0bda, 0x2123), .driver_info = BTUSB_REALTEK | BTUSB_WIDEBAND_SPEECH },
```

**c) Patch в bluetoothd:**
Иногда логика обработки device-quirk должна быть в bluetoothd. Fork BlueZ, patch, build, install.

**d) HID-BPF (kernel 6.3+):**
Для HID-only fix'ов:
```bash
zgrep HID_BPF /proc/config.gz        # HID-BPF — опция ядра, а не модуль
# загрузчик и готовые примеры: https://gitlab.freedesktop.org/libevdev/udev-hid-bpf
```

**e) Firmware update:**
- Обновить `linux-firmware`.
- Если нет — попроси vendor через their channels.

### 6. Submit upstream

Если ты сделал patch, который полезен community:
- Clean code per kernel style (`checkpatch.pl`).
- Reproducer.
- Test plan.
- Submit на `linux-bluetooth@vger.kernel.org` с `git send-email`.
- Subject: `[PATCH] Bluetooth: <subsystem>: <short description>`.

### 7. Документируй для других

В `README.md` твоего capstone:

```markdown
## Problem
<symptoms>

## Affected hardware
- Vendor: <name>
- USB ID / chip: <id>
- Kernel: <version>

## Root cause
<analysis>

## Solution
<patch / workaround>

## Verification
<steps>
```

## Критерии успеха

- Bug устранён ИЛИ
- Имеется документированный stable workaround ИЛИ
- Submitted upstream и есть ack от maintainer'а.
- Reproducer + workaround сохранены в repo.

## Примеры реальных проблем

Перечень частых:

- **«Наушники подключаются как HFP, не A2DP»** — connection priority в bluetoothd.
- **«BT после suspend не возвращается»** — quirk firmware-reload.
- **«Клавиатура roams между ноутбуком и phone»** — bonding state mismatch.
- **«aptX недоступен»** — отсутствует кодек-плагин или vendor disable'ит для chipset'а.
- **«LE Audio не работает»** — kernel/BlueZ слишком стар.

## Ресурсы

- `Documentation/process/submitting-patches.rst`.
- linux-bluetooth mailing list этикет.
- BlueZ contribution guide.
- `Documentation/process/email-clients.rst`.

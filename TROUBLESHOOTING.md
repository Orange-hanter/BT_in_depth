# Troubleshooting: типовые BT-боли и их лечение

Прежде чем гуглить — сюда. Каждая запись: симптом → диагностика → лечение → дальнейшее изучение.

## Универсальный первый шаг

```bash
# Версии всего
hciconfig -a
btmgmt info
bluetoothd --version
journalctl -u bluetooth --since '5 minutes ago'
dmesg | grep -iE 'bluetooth|hci|btusb' | tail -30

# Запусти btmon перед воспроизведением
sudo btmon -w /tmp/issue.snoop &
# Воспроизведи баг
# Останови btmon (Ctrl-C)
btmon -T -r /tmp/issue.snoop | less
```

`btmon`-лог — главное доказательство в любой BT-проблеме. Без него — догадки.

---

## Контроллер не работает

### `hci0` отсутствует в `bluetoothctl list`

**Диагностика:**
```bash
rfkill list                            # не заблокирован ли?
lsusb | grep -i blue                   # USB-донгл виден?
dmesg | grep -iE 'btusb|hci_uart' | tail -20
```

**Лечение:**
- `rfkill unblock bluetooth`.
- Если `dmesg` показывает «firmware load failed» — установи `firmware-realtek` / `firmware-iwlwifi` (зависит от чипсета).
- На UART-BT (Pi, SoC): проверь `hciattach`/`btattach` запущен.

### `bluetoothd` не стартует

**Диагностика:**
```bash
systemctl status bluetooth
journalctl -u bluetooth -b
```

**Лечение:** конфликт с другим стеком (BlueDevil?), corrupted /var/lib/bluetooth/. Backup и удалить.

---

## Pairing / Bonding

### «Не удалось выполнить сопряжение» (Authentication Failed)

**Симптом:** `bluetoothctl pair AA:..` падает с ошибкой.

**Диагностика btmon-логом:**
```
> HCI Event: Encryption Change (0x08)
        Status: ...
        Encryption: Disabled (0x00)
```
или
```
> HCI Event: Authentication Complete (0x06)
        Status: PIN or Key Missing (0x06)
```

**Лечение:**
- Если «PIN or Key Missing» — на одной стороне есть bond, на другой нет.
  ```bash
  bluetoothctl remove AA:BB:CC:DD:EE:FF
  # на устройстве — «forget device» в его UI
  bluetoothctl pair AA:BB:CC:DD:EE:FF
  ```
- Если LE Secure Connections vs Legacy mismatch — выровни поддержку. На свежих стеках LE SC обязателен.
- Удалить старые ключи: `/var/lib/bluetooth/<adapter>/<remote>/`.

### Pairing работает, но connection падает через несколько секунд

**Скорее всего:** Supervision Timeout (LSTO) истёк. В ядре для LE по умолчанию 420 мс (`supervision_timeout` = 42 × 10 мс), устройство может запросить другое значение. Если устройство «уходит в сон», ядро видит молчание и разрывает.

**Лечение:**
- Устройство может запросить другие параметры (L2CAP Connection Parameter Update Request).
- На стороне хоста — `supervision_timeout`, `conn_min_interval`, `conn_max_interval` в `/sys/kernel/debug/bluetooth/hci0/` или `ConnectionSupervisionTimeout` в `/etc/bluetooth/main.conf`, секция `[LE]`.

---

## Клавиатура / мышь

### Клавиатура отваливается через N минут idle

**Причина:** power-save на устройстве + slow re-connect.

**Диагностика:**
```bash
sudo btmon -T | grep -A 3 -E 'Disconnect Complete|Connection Update'
# оставь клавиатуру в покое и посмотри Reason в Disconnect Complete
```

**Лечение:**
- Reason 0x08 (Connection Timeout): увеличь Supervision Timeout.
- Reason 0x13 (Remote User Terminated): клавиатура уснула сама. Проверь, что она `Trusted` и `Bonded` в `bluetoothctl info`: тогда bluetoothd примет её переподключение.
- Проверь `IdleTimeout` в `/etc/bluetooth/input.conf`: 0 — не отключать по простою.

### Мышь «прыгает» / лаги

**Причины:**
- WiFi 2.4 GHz interference.
- BR/EDR vs LE сосуществование на чипе (на дешёвых донглах).
- Polling rate / LE Connection Interval слишком большой.

**Лечение:**
- WiFi на 5 GHz.
- Уменьшить connection interval (через Connection Parameter Update — но устройство должно согласиться).
- Сменить донгл на чип с лучшим Coexistence (Intel AX чаще ОК).

### Клавиатура не вводит сразу после suspend/resume

**Симптом:** просыпаешься, надо нажать клавишу 2-3 раза, чтобы система «увидела».

**Причина:** на resume controller re-init долгий; bond не восстановлен мгновенно.

**Лечение:**
- В `main.conf`: `FastConnectable=true` (если HW поддерживает).
- Скрипт `bluetoothctl power on; bluetoothctl connect AA:..` в systemd `sleep.target` post-resume.
- Альтернатива: USB-BT-донгл вместо встроенного (часто чище через resume).

---

## Наушники / Audio

### Наушники подключаются, но звука нет

**Диагностика:**
```bash
pactl list cards short                 # PulseAudio
wpctl status                           # PipeWire
pactl list sinks
```

**Симптом:** sink есть, но в state SUSPENDED.

**Лечение:**
- В PipeWire: возьми имя из `pactl list sinks short` и выполни `pactl set-default-sink bluez_output.AA_BB_CC_DD_EE_FF.1`.
- Если sink _нет_ — A2DP profile не активен. `bluetoothctl info AA:..` покажет UUIDs; среди них должен быть Audio Sink (0x110b) или Audio Source (0x110a).

### Звук «дребезжит», quality плохая

**Причины:**
- Используется SBC mid-quality. aptX/AAC недоступны.
- WiFi-interference.
- HFP активен (mono mode) — переключи на A2DP profile.

**Диагностика:**
```bash
pactl list sinks | grep -A 5 "Active Port"
journalctl --user -u pipewire-pulse -f
```

**Лечение:**
- Список codec'ов задаёт WirePlumber: `bluez5.codecs` в секции `monitor.bluez.properties`, файл в `~/.config/wireplumber/wireplumber.conf.d/`.
- Проверь, что для нужного codec'а есть плагин `libspa-codec-bluez5-<codec>.so` (модуль 07, warmup).

### При звонке звук плохого качества

**Это нормально для CVSD (8 kHz)**. Лечение: ищи устройство с wideband (mSBC) и chipset с mSBC support. Свежие AirPods умеют, бюджетные часто — нет.

### A2DP / HFP переключается сам в HFP при системном звонке

Это by-design. Хочешь оставить высокое качество — выбери профиль `a2dp-sink` через `pactl set-card-profile` и отключи автопереключение: `wpctl settings --save bluetooth.autoswitch-to-headset-profile false`. Но микрофон не будет работать.

---

## Suspend / Resume

### После suspend BT не возвращается

**Диагностика:**
```bash
dmesg | grep -iE 'bluetooth|hci|btusb' | tail
journalctl --since 'last hour' | grep -iE 'bluetooth|btusb'
```

**Часто:** USB BT-донгл просыпается с broken state. `btusb` пытается re-init, но vendor-firmware crashed.

**Лечение:**
- Создай `/etc/systemd/system/bt-resume.service` и включи его (`systemctl enable bt-resume`):
  ```ini
  [Unit]
  After=suspend.target

  [Service]
  Type=oneshot
  ExecStart=/bin/sh -c 'rfkill block bluetooth; sleep 1; rfkill unblock bluetooth'

  [Install]
  WantedBy=suspend.target
  ```
- Update firmware (см. модуль 08).
- Иногда — пересборка ядра с quirk для конкретного USB-ID в `btusb.c`.

---

## LE-специфика

### Сканирование не находит LE-устройство

**Диагностика:**
```bash
bluetoothctl --timeout 20 scan le
# btmon должен показать LE Advertising Reports
```

**Если не видно advertisements:**
- Устройство в connected state с кем-то ещё (не advertises).
- LE Coded PHY (long range) advertising — твой контроллер может не поддерживать.
- Privacy: RPA меняется каждые 15 мин, ищи по name.

### GATT-чтение возвращает ATT error

Коды ATT errors:
- `0x01` Invalid Handle
- `0x02` Read Not Permitted
- `0x05` Insufficient Authentication
- `0x0F` Insufficient Encryption
- `0x12` Database Out Of Sync
- `0x13` Value Not Allowed
- `0xFF` Out of Range

Если `Insufficient Authentication`/`Encryption` — нужно сначала pair/encrypt.

---

## Firmware

### `Failed to load firmware file: rtl_bt/rtl8761bu_fw.bin`

```bash
sudo apt install firmware-realtek
# или вытащи из вендорского ZIP, положи в /lib/firmware/rtl_bt/
sudo modprobe -r btusb && sudo modprobe btusb
```

### Intel firmware не подходит для контроллера

`btintel` использует hash-mapping для определения нужного firmware. Если update прошёл частично — `dmesg` покажет ошибку. Лечение: обнови `linux-firmware` до версии ≥ 20240220 (или новее по дате).

---

## Когда ничего не помогает

1. Сохрани полный `btmon -w` reproducer.
2. Сохрани `dmesg`, `journalctl -u bluetooth`, версии всего.
3. Открой issue в `linux-bluetooth` mailing list (https://lore.kernel.org/linux-bluetooth/) или GitHub BlueZ project.
4. Воспроизведи на _другом_ контроллере. Если только один — это сам контроллер.
5. Сравни с Windows/Android-устройством той же роли — это иногда показывает «спека vs vendor» discrepancy.

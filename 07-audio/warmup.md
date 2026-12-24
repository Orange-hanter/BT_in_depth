# Warmup — Модуль 07

## 1. Аудио-стек статус

```bash
systemctl --user status pipewire pipewire-pulse wireplumber
pactl info
wpctl status
```

PipeWire должен быть «active». PulseAudio как _legacy_ — на современных дистрибутивах его нет; через `pipewire-pulse` есть совместимость.

## 2. BT-аудио модули

```bash
pactl list modules | grep -i bluez
# или для PipeWire:
pw-cli ls Module | grep -A 5 bluez
```

`module-bluez5-discover` / `libpipewire-module-bluez5` отвечает за интеграцию.

## 3. BT-устройство как card

```bash
# Подключи наушники
bluetoothctl connect AA:..

pactl list cards | grep -A 30 bluez
# или
wpctl status | grep -A 5 Bluetooth
```

Запомни имя card (например `bluez_card.AA_BB_CC_DD_EE_FF`).

## 4. Profile switching

```bash
pactl list cards | grep -A 50 "$CARD" | head -80
# увидишь Profiles:
#   a2dp-sink-aac
#   a2dp-sink-sbc
#   handsfree-head-unit-msbc
#   off
```

Переключи:
```bash
pactl set-card-profile $CARD a2dp-sink-aac
```

## 5. Какие codec'и доступны

PipeWire config:
```bash
cat /usr/share/pipewire/pipewire-pulse.conf.d/*.conf 2>/dev/null
cat /etc/pipewire/pipewire.conf.d/*.conf 2>/dev/null
ls /usr/lib/x86_64-linux-gnu/pipewire-0.3/ | grep bluez
ls /usr/lib/x86_64-linux-gnu/spa-0.2/bluez5/   # codec plugins
```

Здесь должны быть `libspa-codec-bluez5-sbc.so`, `libspa-codec-bluez5-aac.so` и так далее.

Дополнительные codec'и:
```bash
sudo apt install libfreeaptx0 libldacbt-enc2 libldacbt-abr2
```

## 6. SBC vs aptX

Подключи наушники к hi-fi источнику. Слушай в каждом профиле — на сложной музыке (high-frequency content) разница слышна.

`pactl info | grep "Default Sink"` — какой используется сейчас.

## 7. PipeWire debug

```bash
PIPEWIRE_DEBUG=4 pipewire-pulse 2>&1 | grep -i bluez
journalctl --user -u pipewire-pulse -f
```

Можно увидеть codec selection логику.

## 8. SDP UUIDs аудио

```bash
bluetoothctl info AA:..
```

Типичные UUIDs:
- 0x110A Audio Source (наушник может быть «source» для звонка)
- 0x110B Audio Sink
- 0x110D Advanced Audio Distribution (родитель)
- 0x110E AVRCP Controller / 0x110C Target
- 0x111E Hands-Free Profile HF
- 0x111F Hands-Free Profile AG

## 9. LE Audio

LE Audio _свежее_. Проверь наличие:
- Kernel ≥ 6.5.
- BlueZ ≥ 5.65 с `--enable-experimental`.
- PipeWire ≥ 0.3.65 с LC3 codec plugin.

```bash
ls /usr/lib/x86_64-linux-gnu/spa-0.2/bluez5/ | grep lc3
sudo bluetoothd --version
```

В `/etc/bluetooth/main.conf` для experimental — `Experimental = true`.

## Готов?

Идём в [project-18-a2dp-stack.md](project-18-a2dp-stack.md).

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
pw-cli ls Device | grep -i -B2 -A5 bluez
systemctl --user status wireplumber
```

За интеграцию отвечает SPA-плагин `libspa-bluez5.so`, загружает и настраивает его WirePlumber. В чистом PulseAudio это `module-bluez5-discover`.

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
#   a2dp-sink                 (codec AAC)
#   a2dp-sink-sbc
#   a2dp-sink-sbc_xq
#   headset-head-unit         (codec MSBC)
#   headset-head-unit-cvsd
#   off
```

Codec с наивысшим приоритетом получает имя без суффикса. Если это AAC, профиля `a2dp-sink-aac` нет и команда ответит `No such entity`. Бери имена из своего списка.

Переключи:
```bash
pactl set-card-profile $CARD a2dp-sink-sbc
```

## 5. Какие codec'и доступны

PipeWire config:
```bash
cat ~/.config/wireplumber/wireplumber.conf.d/*.conf 2>/dev/null   # секция monitor.bluez.properties
cat /etc/wireplumber/wireplumber.conf.d/*.conf 2>/dev/null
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
systemctl --user stop wireplumber
WIREPLUMBER_DEBUG="spa.bluez5*:4" wireplumber 2>&1 | grep -i bluez   # Ctrl-C, потом start
journalctl --user -u wireplumber -f
```

Можно увидеть codec selection логику.

## 8. SDP UUIDs аудио

```bash
bluetoothctl info AA:..
```

Типичные UUIDs:
- 0x110A Audio Source — у телефона или компьютера. У наушников его обычно нет: микрофон в звонке идёт через HFP, а не A2DP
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
bluetoothctl version
```

В `/etc/bluetooth/main.conf` для experimental — `Experimental = true`.

## Готов?

Идём в [project-18-a2dp-stack.md](project-18-a2dp-stack.md).

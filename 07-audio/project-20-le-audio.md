# Проект 20 — LE Audio: BAP, PACS, LC3, ISO

## Цель

Понять и (где возможно) воспроизвести LE Audio — это будущее BT-аудио. Заменяет A2DP/HFP на LE-stack с лучшей energy и multi-stream возможностями.

## Что вы изучите

- BAP (Basic Audio Profile): Unicast и Broadcast.
- PACS (Published Audio Capabilities Service) — GATT service на устройстве, объявляющий supported codecs.
- ASCS (Audio Stream Control Service) — control plane.
- LC3 codec — обязательный для LE Audio.
- ISO data (Isochronous) — новый тип HCI packet (0x05).
- BIS (Broadcast Isochronous Streams) — Auracast.
- CIS (Connected Isochronous Streams).
- BlueZ + PipeWire LE Audio integration.

## Окружение требования

- **Kernel 6.5+** (обязательно). 6.6+ предпочтительно.
- **BlueZ 5.65+** с `--enable-experimental` и `Experimental = true` в `/etc/bluetooth/main.conf`.
- **PipeWire 0.3.65+** с LC3 codec plugin (`libspa-codec-bluez5-lc3`).
- **LE Audio capable BT chipset**: Intel AX211+, Qualcomm WCN6855+. Старые не поддерживают.
- **LE Audio наушники**: 2024–2025 модели (Sony LinkBuds S, Samsung Galaxy Buds3 Pro, JBL Tour Pro 2).

## Этапы

### 1. Проверка способности

```bash
btmgmt -i 0 commands | grep -i iso
btmgmt info
# смотри Supported LE Features — должны быть Isochronous Broadcaster/Receiver
```

Без ISO support — не получится. Замени контроллер или подожди update firmware.

### 2. Включить experimental

В `/etc/bluetooth/main.conf`:

```ini
[General]
Experimental = true

[LE]
EnableAdvMonInterleaveScan = 1
```

Restart `bluetoothd`.

### 3. Discover PACS

Подключись к LE Audio наушникам:

```bash
bluetoothctl scan le on
# найди наушники
bluetoothctl pair AA:..
bluetoothctl connect AA:..
bluetoothctl menu gatt
> list-attributes
# найди PACS = 0x1850, ASCS = 0x184E
> select-attribute /org/bluez/.../service_pacs/char_sink_pac
> read
```

`Sink PAC` characteristic содержит список Supported Audio Capabilities (codec, sample rate, channels, frame duration).

### 4. PipeWire LE Audio profile

```bash
pactl list cards | grep -A 30 bluez_card.AA_BB_..
# Профили: bap-source-..., bap-sink-...
pactl set-card-profile bluez_card.AA_BB_.. bap-sink-...
```

Запусти аудио (Spotify, audio file). Должно играть через LC3.

### 5. ISO data в btmon

```bash
sudo btmon -t -w leaudio.snoop
# во время play
sudo kill ...
```

В лог:
- `LE Create CIS` events.
- `LE CIS Established`.
- ISO data packets (тип 0x05 в H4).

В Wireshark можно сразу видеть LC3-encoded frames.

### 6. Broadcast (Auracast)

```bash
# твой Linux как broadcast source:
btmgmt -i 0 add-broadcast-source <params>
# или через D-Bus org.bluez.MediaTransport1.Acquire с BAP-broadcaster profile
```

Любое LE Audio устройство в пределах слышимости может подписаться.

### 7. LC3 codec параметры

LC3 умеет:
- Sample rates: 8, 16, 24, 32, 44.1, 48 kHz.
- Frame durations: 7.5 ms, 10 ms.
- Bitrates: 16–500 kbps.

В PACS-объявлении — bitmap supported комбинаций.

### 8. Сравни с A2DP

Тот же треанспорт, но через LE:
- Энергоэффективность.
- Multi-stream (left/right разные ISO streams).
- Latency значительно ниже (10–20 мс vs 100–300 для A2DP).

## Критерии успеха

- LE Audio playback работает в PipeWire.
- Видишь PACS характеристики наушников.
- В `btmon`-логе разобрал ASCS sequence: Config Codec → Config QoS → Enable → Streaming.
- (Опц.) Broadcast source работает: второе LE Audio устройство принимает поток.

## Часто проблемы

- «Профиль bap-sink не появляется» — Experimental не включён, или BlueZ слишком стар.
- «No supported codec» — PipeWire не нашёл `libspa-codec-bluez5-lc3.so`.
- «Setup failed» — chipset не поддерживает ISO.
- Звук «прыгает» — пока что LE Audio в Linux менее стабилен, чем A2DP. Это норма для 2024–2025 переходного периода.

## Ресурсы

- BAP spec 1.0.1.
- PACS spec.
- ASCS spec.
- BlueZ `profiles/audio/bap.c` и `media.c`.
- PipeWire wiki, секция «LE Audio».
- LWN: «Bluetooth Low Energy Audio in Linux».

# Проект 18 — A2DP вертикальный срез

## Цель

Пройти A2DP сверху вниз: от приложения, через PipeWire, BlueZ, kernel, до радио. Понимать каждый компонент. Уметь debug-ить «нет звука» и «звук дребезжит».

## Что вы изучите

- A2DP architecture: source vs sink.
- AVDTP signaling: Discover, Get Capabilities, Set Configuration, Open, Start, Suspend, Close.
- SBC codec параметры (sampling, channels, blocks, subbands, allocation method, bitpool).
- Codec extensions: AAC, aptX (classic/HD/LL/Adaptive), LDAC.
- AVRCP control plane.
- PipeWire BT module flow.
- Choosing codec при паре «source supports {SBC, AAC, aptX}, sink supports {SBC, aptX}».

## Этапы

### 1. Diagram стека

Нарисуй на бумаге:

```
[Player app] → libpulse / libpipewire client API
       │
       ▼
[PipeWire server]
       │
       ▼
[module-bluez5] — talks to BlueZ over D-Bus, и одновременно держит L2CAP socket для media
       │
       ▼ (SBC/AAC/aptX/LDAC encoder в user-space)
[BlueZ profile_a2dp_source]
       │ AVDTP signaling
       ▼
[kernel L2CAP socket]
       │ ACL data over L2CAP CID
       ▼
[btusb driver]
       │ USB / UART HCI
       ▼
[BT chip] — radio
       │
       ▼ over the air
[BT headphones]
```

### 2. Codec negotiation: btmon

```bash
sudo btmon -w a2dp.snoop &
bluetoothctl connect AA:BB:..
# открой плеер, начни играть
# через 10 сек — pause
bluetoothctl disconnect AA:BB:..
sudo kill %1
```

В лог найди:
1. ACL connect.
2. SDP service discovery (PSM 0x0001).
3. AVDTP signaling channel (PSM 0x0019) connect.
4. AVDTP commands:
   - `AVDTP_DISCOVER` (0x01): источник запрашивает endpoints.
   - `AVDTP_GET_CAPABILITIES` (0x02): подробности конкретного endpoint.
   - `AVDTP_SET_CONFIGURATION` (0x03): выбор codec + параметры.
   - `AVDTP_OPEN` (0x06): открыть streaming канал (другой L2CAP CID).
   - `AVDTP_START` (0x07): начать поток.
5. Media data — на streaming канале, в L2CAP packets.

### 3. Чтение AVDTP-параметров

В `Set Configuration` ищи Media Codec Capabilities. Сравни со спекой A2DP 1.4.

Для SBC payload-byte:
- byte 0: sampling_frequency | channel_mode (high nibble), block_length | subbands | allocation_method (low nibble).
- byte 1: min_bitpool.
- byte 2: max_bitpool.

Заполни таблицу из своего лога.

### 4. Эксперимент с codec'ом

```bash
pactl set-card-profile bluez_card.AA_BB_.. a2dp-sink-aac
# или
pactl set-card-profile bluez_card.AA_BB_.. a2dp-sink-sbc
```

При недоступности профиля — нет нужного плагина. Установи `pipewire-codec-aac`, `libldac`, `libfreeaptx`.

### 5. Throughput / quality

Проиграй sin sweep (например, `sox -n -c 2 -r 48000 sweep.wav synth 30 sine 20-20000`). Запиши output (например, телефоном) и сравни spectrogram'ы для SBC vs AAC vs aptX.

### 6. Latency

A2DP latency обычно 100–300 мс (буферизация в наушниках). Для low-latency используют aptX LL / FastStream.

Измерь: запусти видео, смотри на sync губ. Или используй ad-hoc audio-video sync test.

### 7. AVRCP

```bash
# пока играет:
bluetoothctl
> menu player
# или через playerctl
playerctl pause
playerctl next
```

В `btmon` появятся AVCTP frames с PASS THROUGH commands.

### 8. Source vs Sink

Сделай Linux _source_ для умной колонки. И _sink_ для приёма от телефона. Оба возможны:
- Linux source: подключаешься к колонке, play media.
- Linux sink: paired с phone, в `pactl list cards` появляется bluez source — phone стрим _в_ Linux.

```bash
# для sink-mode:
pactl set-card-profile bluez_card.AA_BB_.. a2dp-source
# theard-side: на phone выбери «play through Linux»
```

## Критерии успеха

- Понимаешь все компоненты A2DP-pipeline.
- Знаешь, какие codec'и реально доступны на твоём стек'е, и можешь переключать.
- В `a2dp-flow.md` подробно расписаны AVDTP-стадии.
- Можешь объяснить, _почему_ дроп в звук на конкретном codec'е (исследовал hex SBC frame'ов).

## Расширения

- Compile свой PipeWire codec-plugin (например, эксперимент с FLAC-like lossless).
- Замени bitpool в SBC — увидишь, как меняется bitrate.
- Имитируй weak signal: положи BT в железный «клетку» / разделение комнатой. Смотри, как BT-стек реагирует (drop, lower bitpool, re-buffer).

## Ресурсы

- A2DP spec 1.4.
- AVDTP spec.
- PipeWire BlueZ wiki: https://docs.pipewire.org/page_module_bluez5.html
- `bluez/profiles/audio/`.
- Pieter Hintjens, Ричард Хьюз — статьи про BlueZ audio.

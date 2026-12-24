# Модуль 07 — Bluetooth Audio: A2DP, HFP, LE Audio

Аудио — самая частая боль («ну хоть звук бы стабильный») и самая глубокая по архитектуре: тут пересекаются codec'и, profile state machines, PipeWire/PulseAudio integration, и кодек-плагины.

## Цели

- A2DP: full pipeline от приложения до радио. Codec negotiation (SBC, AAC, aptX, LDAC, LC3).
- AVDTP: signaling и streaming.
- AVRCP: media control.
- HFP/HSP: voice channel, AT-commands, SCO/eSCO.
- LE Audio: BAP, PACS, ASCS. LC3 codec. ISO data.
- PipeWire BT module: где конфигурируется, как добавить codec.
- Codec-плагины BlueZ: `libldac`, `libfreeaptx`.

## Чтение

- ★ A2DP 1.4 spec.
- ★ AVDTP spec.
- ★ AVRCP 1.6.
- ★ HFP 1.8.
- ★ BAP, PACS, ASCS specs (для LE Audio).
- ★ PipeWire docs: https://docs.pipewire.org/page_module_bluez5.html
- BlueZ `profiles/audio/`.

## Поток

1. [warmup.md](warmup.md).
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                              | Тема                          |
| -- | ------------------------------------------------- | ----------------------------- |
| 18 | [project-18-a2dp-stack.md](project-18-a2dp-stack.md) | A2DP стек: вертикальный срез |
| 19 | [project-19-hfp.md](project-19-hfp.md)           | HFP: AT, SCO, mSBC           |
| 20 | [project-20-le-audio.md](project-20-le-audio.md) | LE Audio: BAP, LC3            |

## Критерий

Можете объяснить: почему aptX не работает на вашем устройстве (codec не поддержан / chipset не поддерживает / PipeWire не загрузил плагин / device side не negotiated). И починить, если возможно.

# Checkpoint — Модуль 04

## Вопросы

Сверка — [answers.md](answers.md).

1. Что такое PSM и CID в L2CAP?
2. Чем BR/EDR L2CAP отличается от LE CoC по flow control?
3. Что такое ERTM и когда он нужен?
4. Структура `sockaddr_l2`.
5. Что такое DLCI в RFCOMM? Сколько каналов поддерживает?
6. Как RFCOMM-сервис анонсируется через SDP?
7. Чем SCO отличается от eSCO?
8. Что такое CVSD vs mSBC, в каких профилях используется?
9. Почему SCO иногда «не достать из user-space»?
10. Что такое MTU в L2CAP, и как происходит negotiation?

## Задачи

- [ ] BR/EDR L2CAP echo-сервер работает.
- [ ] LE CoC echo-сервер работает.
- [ ] RFCOMM serial bridge + pty работает.
- [ ] SCO-захват WAV из HFP-звонка (хотя бы понимание, если железо не позволяет).
- [ ] В `btmon`-логах видно signaling, MTU negotiation, ERTM frames.

## Мини-задача

Открой `btmon`-лог с A2DP-сессии (запусти `bluetoothctl connect AA:..` к наушникам, начни проигрывать музыку, останови, отключись). Найди:
- L2CAP signaling: connection request на PSM 0x0019 (AVDTP).
- AVDTP signaling (SET_CONFIGURATION, OPEN, START).
- Audio data в L2CAP packets на dynamic CID.

Опиши последовательность в `a2dp-flow.md` — это пригодится в модуле 07.

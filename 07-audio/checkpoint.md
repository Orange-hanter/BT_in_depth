# Checkpoint — Модуль 07

## Вопросы

Сверка — [answers.md](answers.md).

1. A2DP source vs sink — где source, где sink в паре «phone-наушники»?
2. Что делает AVDTP_SET_CONFIGURATION? Какие параметры там оговариваются?
3. Чем SBC отличается от AAC по подходу к компрессии?
4. Что такое CVSD vs mSBC, и где это уместно?
5. Как HFP выбирает codec? Какая AT-команда?
6. Что такое BAP, PACS, ASCS в LE Audio?
7. Какой codec обязателен для LE Audio?
8. Чем CIS отличается от BIS?
9. PipeWire vs PulseAudio в BT-стеке — что лучше и почему?
10. Почему aptX часто не доступен на Linux out-of-the-box?

## Задачи

- [ ] Полный разбор AVDTP трансакции при подключении наушников.
- [ ] Codec switching между SBC/AAC/aptX работает.
- [ ] AT-обмен HFP разобран и описан.
- [ ] (Если есть железо) LE Audio play через LC3 работает.
- [ ] Документировано, какой codec используется по умолчанию у твоих наушников, и почему.

## Мини-задача

Открой `pactl list cards` своего bluez_card. Перечисли все профили и объясни, что значит каждый суффикс (`-sbc`, `-aac`, `-msbc`, `-head-unit`, `-audio-gateway`, `-sink`, `-source`).

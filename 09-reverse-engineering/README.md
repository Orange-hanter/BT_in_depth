# Модуль 09 — Reverse Engineering

Здесь — навыки разбора чёрных ящиков: вендорских устройств, чьи протоколы недокументированы. Это нужно для:
- Создания open-source поддержки проприетарных устройств.
- Security research.
- Debugging несовместимостей.
- Понимания, как _работает_ другой стек (Android, Windows).

⚠ **Этика и закон**. RE _твоих собственных_ устройств — обычно legal и moral. RE чужих устройств в коммерческих целях — может нарушать DMCA, GDPR, terms of service. Не используй этот модуль для атак или коммерческой выгоды без явного разрешения.

## Цели

- Capture сырого RF (как минимум LE — Coded PHY поддержка опционально).
- Анализ btsnoop от другой ОС (Android `btsnoop_hci.log`).
- MITM-attack для перехвата ключей при pairing'е твоего собственного устройства.
- Extract / dump firmware из BT-контроллера в runtime.
- Reverse vendor-протокола в companion app (Android APK reversing).

## Чтение

- ★ Mike Ryan, _Bluetooth: With Low Energy comes Low Security_ (USENIX paper).
- ★ Mantz, Heinze, Hollick, _InternalBlue: Bluetooth Binary Patching and Experimentation Framework_.
- ★ Sniffle (NCC Group) docs.
- Andrew «bunnie» Huang, _The Hardware Hacker_ (No Starch Press) — общая методология RE.
- frida.re — для Android RE.

## Поток

1. [warmup.md](warmup.md).
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                                              | Тема                                |
| -- | ----------------------------------------------------------------- | ----------------------------------- |
| 24 | [project-24-passive-sniff.md](project-24-passive-sniff.md)        | Пассивный sniffing с nRF / Ubertooth|
| 25 | [project-25-mitm-emulate.md](project-25-mitm-emulate.md)          | MITM через эмуляцию                 |
| 26 | [project-26-firmware-extract.md](project-26-firmware-extract.md)  | Извлечение firmware из контроллера  |
| 27 | [project-27-vendor-protocol.md](project-27-vendor-protocol.md)    | RE vendor-протокола приложения      |

## Критерий

Возьмите BT-устройство без open-source драйвера (умные весы, фитнес-tracker), снимите его протокол, и напишите собственный Linux-клиент, выполняющий хотя бы _одну_ функцию приложения (read battery, read measurement, control LED).

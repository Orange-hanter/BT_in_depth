# Bluetooth In-Depth on Linux — глубокий обучающий курс

Курс из 33 проектов (плюс подготовительный №00), который проводит от нулевого понимания «как устроен Bluetooth-стек на Linux» до:
- разработки собственных драйверов для BT-чипов и устройств,
- написания GATT-серверов/клиентов и кастомных профилей,
- понимания и отладки HID/Audio/HFP/LE Audio,
- реверс-инжиниринга вендорских протоколов и прошивок BT-контроллеров,
- решения реальных проблем с клавиатурами/наушниками/мышками.

Если вам приходилось бороться с «не подключаются наушники после suspend», «клавиатура отваливается через 10 минут», «codec aptX не выбирается» — этот курс даст вам инструменты не _страдать_, а _чинить_.

## Кому подходит

- Linux power-user или системный программист (C/Python обязательны; Rust полезен).
- Готов к двум транспортам сразу: USB-BT-донгл и/или UART-BT (на SoC).
- Имеет хотя бы 1–2 BT-устройства для практики (мышь, наушники, BLE-таг).
- Прошёл основы Linux низкого уровня (или изучает их параллельно).

## С чего начать

1. Прочти этот README и [ROADMAP.md](ROADMAP.md).
2. Загляни в [STUDY_TIPS.md](STUDY_TIPS.md) и [GLOSSARY.md](GLOSSARY.md).
3. Открой [TROUBLESHOOTING.md](TROUBLESHOOTING.md) — может быть, твоя _текущая_ боль уже описана. Это первая мотивация двигаться дальше.
4. Иди в [00-setup/](00-setup/README.md) и собери лабораторию.
5. По модулям: сначала `warmup.md`, потом проекты, потом `checkpoint.md`, сверка — `answers.md`.

## Шпаргалки и справка

- [INDEX.md](INDEX.md) — все проекты одной таблицей.
- [GLOSSARY.md](GLOSSARY.md) — термины: HCI, ACL, SCO, L2CAP, ATT, GATT, GAP, HOGP, A2DP, BAP, и т.д.
- [STUDY_TIPS.md](STUDY_TIPS.md) — как учить эту тему эффективно (она специфична — больше read-the-spec, чем read-the-code).
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) — лечение типовых болей.
- [READING.md](READING.md) — спецификации, книги, blog'и, доклады.
- [cheatsheets/](cheatsheets/) — bluetoothctl, btmgmt, btmon, D-Bus API BlueZ, Wireshark для BT, HCI commands.
- [lab/](lab/README.md) — виртуальный стенд: два эмулируемых контроллера, железо не нужно.
- [samples/](samples/README.md) — эталонные трассы btsnoop с заданиями и ответами.
- [templates/](templates/) — скелеты для GATT-серверов, HCI-программ, парсеров btsnoop, driver'ов.

## Как устроен курс

```
NN-module-name/
├── README.md         — обзор, цели, что прочитать в спеке и в дереве ядра
├── theory.md         — сжатая теория (пока только модуль 05)
├── warmup.md         — короткие упражнения (30–90 мин)
├── checkpoint.md     — самопроверка
├── answers.md        — ответы на вопросы самопроверки (модули 00–09)
└── project-NN-*.md   — проекты модуля
```

Каждый проект: цель → ключевые концепции → окружение → этапы → критерии успеха → расширения → ресурсы.

## Маршрут

| #  | Модуль                                                | Что осваиваем                                          |
| -- | ----------------------------------------------------- | ------------------------------------------------------ |
| 00 | [Среда](00-setup/README.md)                           | BlueZ, btmon, btmgmt, Wireshark, kernel sources, USB sniffer |
| 01 | [Bluetooth fundamentals](01-fundamentals/README.md)   | BR/EDR vs LE, controller/host split, GAP, профили      |
| 02 | [HCI: язык хоста с контроллером](02-hci/README.md)    | HCI commands/events, ACL/SCO, btsnoop, raw HCI socket  |
| 03 | [BlueZ + D-Bus](03-bluez/README.md)                   | Архитектура bluetoothd, D-Bus API, mgmt-сокет          |
| 04 | [L2CAP, RFCOMM, SCO](04-l2cap-sco/README.md)          | Базовые транспорты поверх HCI                          |
| 05 | [LE и GATT](05-le-gatt/README.md)                     | Advertising, scanning, GATT, скорость, приватность, кэш |
| 06 | [HID over Bluetooth](06-hid/README.md)                | HID-profile, HOGP, uhid, отладка клавиатур/мышей       |
| 07 | [Аудио: A2DP, HFP, LE Audio](07-audio/README.md)      | Codec negotiation, PipeWire, AVRCP, codec-плагины      |
| 08 | [Драйверы и прошивки](08-drivers-firmware/README.md)  | btusb, btintel/btrtl/btbcm/btmtk/btqca, firmware load  |
| 09 | [Реверс-инжиниринг](09-reverse-engineering/README.md) | Sniffing, MITM, firmware extraction, vendor-протоколы  |
| 10 | [Capstone](10-capstone/README.md)                     | Чинить реальное устройство, писать стек/драйвер с нуля |

## Целевая платформа

- Linux 6.6 LTS+ на хосте (для свежих BlueZ-фич и LE Audio в kernel).
- BlueZ 5.66+ (LE Audio, ISO). Лучше 5.72+.
- PipeWire 1.0+ для аудио-стека.
- Минимум один USB-BT-донгл (RTL/CSR/Intel/Broadcom — каждый со своим характером). Большая часть модулей 02–05 проходится и без него, на [lab/](lab/README.md).
- Опционально: nRF52840 USB dongle для роли «sniffer» и для своего LE-устройства, донгл на TI CC2652P под Sniffle, Raspberry Pi с UART-BT (для UART-стека), Ubertooth One.

## Принципы

1. **Спека — это закон.** Bluetooth-стандарт (5.x) — твой первый источник. Любая статья — _вторичная_.
2. **`btmon` всегда включён.** Параллельный canonical trace всего, что происходит. Без него — гадание.
3. **Понимать оба стека: kernel и userland.** BlueZ — двухуровневая система; без понимания обоих звеньев баги непочинимы.
4. **Делать руками, потом через библиотеки.** Hello-GATT сначала через raw HCI, потом через `dbus-fast`, потом через C+sd-bus.
5. **Документировать вендорские отклонения.** Не бывает «правильного BT» — есть «правильный _в этом_ чипсете». Каждый эксперимент — заметка в `lab-notes/`.

## Проверка курса

`make docs` проверяет ссылки, блоки кода и полноту ответов. `make lab` запускает шаблоны и пример драйвера на виртуальных контроллерах с настоящими ядром и `bluetoothd`. То же делает [workflow](.github/workflows/check.yml) для GitHub.

## Лицензия

Тексты и трассы в `samples/` — [CC BY 4.0](LICENSE), © 2026 Daniil Akhramiuk. Код в `templates/`, `check/`, `lab/` и блоки кода в текстах — [MIT](LICENSE-CODE).

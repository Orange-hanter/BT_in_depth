# Модуль 04 — L2CAP, RFCOMM, SCO

Эти три транспорта поверх HCI — основа _всех_ профилей. A2DP — это L2CAP. HFP — это RFCOMM + SCO. HID — это L2CAP. Понимать их = понимать как любой профиль работает «снизу».

## Цели

- Открыть L2CAP socket из C: connection-oriented и connectionless.
- Понять, как L2CAP делает MTU negotiation, ERTM (BR/EDR), fragmentation.
- Открыть RFCOMM socket — serial-like канал поверх L2CAP.
- Открыть SCO socket — голосовой transport для HFP.
- Работа с LE Connection-Oriented Channels (LE CoC, BLE 4.1+).

## Чтение

- ★ Core Spec **Vol 3 Part A** «L2CAP».
- ★ Core Spec **Vol 3 Part B** «SDP».
- Core Spec **Vol 4 Part E** sections on ACL/SCO.
- RFCOMM spec (Bluetooth supplement).
- BlueZ: `lib/bluetooth/{bluetooth,l2cap,rfcomm,sco}.h`, `doc/l2cap-protocol.rst`, `doc/rfcomm-protocol.rst`, `doc/sco-protocol.rst`.

## Поток

1. [warmup.md](warmup.md).
2. Проекты.
3. [checkpoint.md](checkpoint.md).

## Проекты

| #  | Файл                                                  | Тема                                |
| -- | ----------------------------------------------------- | ----------------------------------- |
| 09 | [project-09-l2cap-server.md](project-09-l2cap-server.md) | L2CAP echo server (LE + classic) |
| 10 | [project-10-rfcomm.md](project-10-rfcomm.md)         | RFCOMM serial bridge                |
| 11 | [project-11-sco-audio.md](project-11-sco-audio.md)   | SCO/eSCO audio dump из HFP-звонка   |

## Критерий

Можете без BlueZ-помощи на стороне приложения: открыть L2CAP socket, договориться о MTU, прокачать большой блок, корректно обрабатывая ERTM/streaming/basic modes.

# Проект 11 — SCO/eSCO: захватить голос из HFP-звонка

## Цель

Понять, как BT передаёт голос: открыть SCO socket из C, прочитать сырые байты, декодировать (CVSD/mSBC) в PCM и сохранить в WAV. Это даёт глубокое понимание HFP «на уровне байт».

## Что вы изучите

- SCO vs eSCO: фиксированные slot'ы поверх baseband, отдельные HCI-handle'ы.
- Codec'и SCO: CVSD (8 kHz narrowband), mSBC (16 kHz wideband).
- HCI commands: `Setup_Synchronous_Connection`, `Enhanced_Setup_Synchronous_Connection`.
- WBS (Wideband Speech) — переговоры о mSBC.
- SCO socket в Linux: `BTPROTO_SCO`.

## Окружение

- BT-гарнитура или HFP-совместимое устройство (телефон).
- Linux 6.x — современный hci_sock с SCO поддержкой.
- BlueZ + ofono / PipeWire HFP (выбери что используешь — для нашего проекта надо отключить).

## Ограничения

- Не все донглы поддерживают SCO over HCI (есть «PCM bus» вариант — звук идёт через отдельный аудио-bus в чип, не через HCI). Тогда из user-space не достать.
  - Проверь: `hciconfig -a` → `SCO MTU`. Нулевой MTU означает, что SCO через HCI нет.
  - Если контроллер сообщает неверный SCO MTU: `modprobe -r btusb && modprobe btusb force_scofix=1`.
- BlueZ/PipeWire может уже использовать SCO — отключи HFP profile перед твоим тестом.

## Этапы

### 1. Прочесть конфигурацию SCO

```bash
hciconfig hci0 -a
hciconfig hci0 voice         # voice setting (CVSD/A-law/μ-law)
```

`Voice setting 0x0060` = CVSD в эфире, линейный 16-битный PCM на HCI. Для mSBC используется `0x0003` (transparent): контроллер передаёт кадры как есть.

### 2. SCO socket

```c
#include <bluetooth/bluetooth.h>
#include <bluetooth/sco.h>

int s = socket(AF_BLUETOOTH, SOCK_SEQPACKET, BTPROTO_SCO);

struct sockaddr_sco la = { .sco_family = AF_BLUETOOTH };
bacpy(&la.sco_bdaddr, BDADDR_ANY);
bind(s, (struct sockaddr *)&la, sizeof(la));
listen(s, 1);

int cli = accept(s, NULL, NULL);
// или connect(s, ...) к peer
```

### 3. Принять SCO от наушников

Идея: пусть PipeWire/oFono сделают _connect_ ACL и pair, но SCO откроем мы. Это сложно — обычно SCO accept-ится первой стороной, которая открыта.

Альтернатива: сделай свой full-stack HFP HF agent (см. модуль 07).

Для учебной цели — попроси phone начать звонок. На Linux выполни:
1. ACL + RFCOMM channel к Audio Gateway.
2. AT commands negotiation (HFP HF).
3. На `+BCS: 2` (mSBC) или `+BCS: 1` (CVSD) от телефона ответь `AT+BCS=` с тем же номером.
4. После завершения AT-handshake — phone посылает `RING`.
5. `ATA` (answer).
6. Phone посылает `+CIEV: 2,1` (call active).
7. _Тогда_ создаётся SCO link.

### 4. Чтение и сохранение

```c
char buf[1024];
ssize_t n;
FILE *f = fopen("/tmp/sco.raw", "wb");
while ((n = read(cli, buf, sizeof(buf))) > 0) {
    fwrite(buf, 1, n, f);
}
fclose(f);
```

`buf` — это либо линейный PCM (CVSD кодирует и декодирует сам контроллер), либо mSBC-кадры по 60 байт каждые 7.5 мс.

### 5. Декодирование

Для CVSD в файле уже PCM 8 kHz, 16 бит, signed: `sox -t raw -e signed -b 16 -c 1 -r 8000 /tmp/sco.raw sco.wav` — слушай.

mSBC = SBC с фиксированным конфигом (16 kHz, mono, 16-bit, blocks=15, subbands=8, ...). Используй libsbc:

```c
#include <sbc/sbc.h>
sbc_t sbc;
sbc_init_msbc(&sbc, 0);
// в цикле:
sbc_decode(&sbc, in_buf, sizeof(in_buf), out_pcm, sizeof(out_pcm), NULL);
```

### 6. Параллельный `btmon`

Открой `btmon`, найди `Synchronous_Connection_Complete` event. Заметь:
- Air mode (CVSD / Transparent для mSBC).
- TX/RX bandwidth.
- Max latency.
- Retransmission Effort (eSCO).

## Критерии успеха

- WAV-файл создан, слышишь голос.
- Корректное декодирование mSBC (если поддержано железом).
- Логи в `btmon` совпадают со спекой Vol 4 Part E (Synchronous_Connection_*).

## Расширения

- Записывай и отправляй: открой WAV, приведи к 8 kHz/16 бит PCM, шли через SCO как «синтетический микрофон». Phone должен услышать твою «речь».
- Эксперимент с задержкой: какая end-to-end latency?
- Сравни CVSD vs mSBC качество на тестовом голосе.

## Если SCO не доступен из user-space

Это типично для встроенных BT-чипов ноутбуков (Realtek/Intel в ноутах), где SCO идёт через PCM bus прямо в audio codec. Тогда:
- Используй внешний USB-BT-донгл со «SCO over HCI».
- Или захватывай audio с loopback: PipeWire `bluez_input.<bdaddr>.headset_head_unit` — твой capture-source.

## Ресурсы

- Core Spec Vol 4 Part E sections `Setup_Synchronous_Connection`, eSCO.
- HFP 1.8 spec (для negotiation).
- libsbc: https://git.kernel.org/pub/scm/bluetooth/sbc.git.
- BlueZ `tools/scotest.c`.

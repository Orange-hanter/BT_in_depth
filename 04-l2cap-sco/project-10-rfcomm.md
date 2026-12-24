# Проект 10 — RFCOMM: serial bridge поверх Bluetooth

## Цель

Создать «BT-serial» канал: одна программа binds RFCOMM channel и шлёт строки; другая (на peer) connects и принимает. Сделать поверх — bridge на pty, чтобы любая программа (gtkterm/minicom) видела `/dev/pts/N` как обычный serial.

## Что вы изучите

- RFCOMM как multiplexed serial: до 30 server channel поверх одного L2CAP-канала.
- `sockaddr_rc` и socket API.
- SDP: как _объявить_ RFCOMM-сервис, чтобы peer мог найти channel.
- Связь RFCOMM ↔ профили (HFP, SPP — Serial Port Profile, OBEX).

## Этапы

### 1. RFCOMM server

```c
#include <bluetooth/bluetooth.h>
#include <bluetooth/rfcomm.h>

int srv = socket(AF_BLUETOOTH, SOCK_STREAM, BTPROTO_RFCOMM);
struct sockaddr_rc la = {
    .rc_family = AF_BLUETOOTH,
    .rc_channel = 4,                       // 1-30
};
bacpy(&la.rc_bdaddr, BDADDR_ANY);
bind(srv, (struct sockaddr *)&la, sizeof(la));
listen(srv, 5);
```

### 2. SDP-объявление (так peer найдёт)

Опционально, но без этого peer должен знать channel заранее.

Через BlueZ D-Bus:
- `org.bluez.ProfileManager1.RegisterProfile(path, uuid, options)` с `options` содержащими `Channel` и `Role: "server"`.

По умолчанию `bluetoothd` пропускает подключение к профилю, только если его подтвердил агент (`AuthorizeService`) или устройство доверенное (`bluetoothctl trust`); опция `RequireAuthorization: false` отключает проверку. Иначе клиент получает `Connection refused`, хотя запись в SDP видна.

Через legacy libsdp:
```c
#include <bluetooth/sdp.h>
#include <bluetooth/sdp_lib.h>
// пример: bluez/tools/sdptool.c, функция add_sp
```

### 3. Client

```c
int cli = socket(AF_BLUETOOTH, SOCK_STREAM, BTPROTO_RFCOMM);
struct sockaddr_rc ra = { .rc_family = AF_BLUETOOTH, .rc_channel = 4 };
str2ba("AA:BB:CC:DD:EE:FF", &ra.rc_bdaddr);
connect(cli, (struct sockaddr *)&ra, sizeof(ra));
write(cli, "hello\n", 6);
```

`connect` возвращает `Host is down`, если вторая сторона не принимает соединения (page scan выключен). BlueZ включает его, когда адаптер discoverable или уже есть сопряжённые BR/EDR-устройства. Pairing заранее не обязателен: ядро начнёт его само при подключении. Если pairing не прошёл, `connect` возвращает `Permission denied`.

### 4. pty bridge

Создай псевдо-tty:

```c
#include <pty.h>

int master, slave;
char name[64];
openpty(&master, &slave, name, NULL, NULL);
printf("pty at %s\n", name);
```

Теперь bridge:
- Поток A: `read(rfcomm_fd)` → `write(master)`.
- Поток B: `read(master)` → `write(rfcomm_fd)`.

Используй `epoll`/`poll`. Переведи pty в raw-режим (`cfmakeraw` и `tcsetattr` на `slave`), иначе терминал вернёт данные эхом и изменит переводы строк. После запуска кто угодно может `minicom -D /dev/pts/N`.

### 5. Полезно для HFP debugging

HFP — это RFCOMM + AT commands. После pairing наушников посмотри, какой channel у HFP HF/AG:

```bash
bluetoothctl info AA:BB:CC:DD:EE:FF
# UUIDs покажут Hands-Free (0x111E) и/или AG
sdptool browse AA:BB:CC:DD:EE:FF | grep -A 5 Hands-Free  # legacy
```

Подключись к этому channel'у вместо `pulseaudio`/`pipewire`, посмотри AT-команды, что наушники шлют.

Внимание: если PipeWire уже использует профиль — не сможешь забрать channel. Disconnect HFP в bluetoothctl.

## Критерии успеха

- Echo-сервер на RFCOMM работает между двух BT-хостов.
- pty bridge виден как `/dev/pts/N`, `minicom -D /dev/pts/N` отправляет/получает.
- В `btmon` чётко виден RFCOMM-протокол с DLCI и multiplexing.

## Расширения

- Реализуй mini-OBEX over RFCOMM (file push).
- Подключись к HFP-сервису смартфона и эмулируй HF: попроси battery (`AT+CIND?`), позови абонента (`ATD`).

## Ресурсы

- RFCOMM spec.
- [check/rfcomm-pty.c](../check/rfcomm-pty.c) — рабочий пример сервера, клиента и моста; сначала напиши свой.
- BlueZ `tools/rctest.c`, `test/test-profile`.
- HFP 1.8 spec (для AT-команд).

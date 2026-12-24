# Проект 09 — L2CAP echo-сервер (LE и BR/EDR)

## Цель

Реализовать L2CAP echo-сервер на двух транспортах:
- BR/EDR L2CAP с user PSM.
- LE L2CAP Connection-Oriented Channel (LE CoC, BLE 4.1+).

Затем — клиент с другого устройства (или второго контроллера) подключается, шлёт данные, получает обратно.

## Что вы изучите

- `sockaddr_l2` структура: PSM, BD_ADDR, addr_type.
- `setsockopt(BT_*)`: `BT_DEFER_SETUP`, `BT_FLUSHABLE`, `BT_POWER`, `BT_SECURITY`.
- L2CAP modes: Basic, ERTM и Streaming (BR/EDR), LE credit-based.
- LE CoC: credit-based flow control.
- Эхо-клиент через `l2test` из BlueZ для теста (или второй C-программой).

## Этапы

### 1. Базовый BR/EDR server (см. также templates/le-l2cap-server.c)

```c
int srv = socket(AF_BLUETOOTH, SOCK_SEQPACKET, BTPROTO_L2CAP);

struct sockaddr_l2 la = {
    .l2_family = AF_BLUETOOTH,
    .l2_psm = htobs(0x1001),                 // user PSM (odd >= 0x1001)
    .l2_bdaddr_type = BDADDR_BREDR,
};
bacpy(&la.l2_bdaddr, BDADDR_ANY);
bind(srv, (struct sockaddr *)&la, sizeof(la));
listen(srv, 5);

// accept loop
```

PSM на BR/EDR: для user services — нечётный, > 0x1000.

### 2. LE CoC server

```c
int srv = socket(AF_BLUETOOTH, SOCK_SEQPACKET, BTPROTO_L2CAP);
struct sockaddr_l2 la = {
    .l2_family = AF_BLUETOOTH,
    .l2_psm = htobs(0x0083),                 // LE PSM
    .l2_bdaddr_type = BDADDR_LE_PUBLIC,
};
bacpy(&la.l2_bdaddr, BDADDR_ANY);
bind(srv, ...); listen(...);
```

LE PSM: 0x0001-0x007F SIG-assigned, 0x0080-0x00FF dynamic.

### 3. setsockopt параметры

```c
struct bt_security sec = { .level = BT_SECURITY_LOW };
setsockopt(srv, SOL_BLUETOOTH, BT_SECURITY, &sec, sizeof(sec));

// MTU (только BR/EDR)
struct l2cap_options opts = {0};
socklen_t olen = sizeof(opts);
getsockopt(srv, SOL_L2CAP, L2CAP_OPTIONS, &opts, &olen);
opts.imtu = 1024; opts.omtu = 1024;
setsockopt(srv, SOL_L2CAP, L2CAP_OPTIONS, &opts, sizeof(opts));
```

Для LE CoC вместо `L2CAP_OPTIONS` — `BT_RCVMTU` (`BT_SNDMTU` только читается, его задаёт peer):

```c
uint16_t mtu = 1024;
setsockopt(srv, SOL_BLUETOOTH, BT_RCVMTU, &mtu, sizeof(mtu));
```

### 4. Тест: клиент

Со второго хоста или другого контроллера на твоём:

```c
int cli = socket(AF_BLUETOOTH, SOCK_SEQPACKET, BTPROTO_L2CAP);
struct sockaddr_l2 ra = {
    .l2_family = AF_BLUETOOTH,
    .l2_psm = htobs(0x0083),
    .l2_bdaddr_type = BDADDR_LE_PUBLIC,
};
str2ba("AA:BB:CC:DD:EE:FF", &ra.l2_bdaddr);
connect(cli, (struct sockaddr *)&ra, sizeof(ra));
write(cli, "hello", 5);
char buf[64]; int n = read(cli, buf, sizeof(buf));
```

### 5. Параллельный `btmon`

Открой `btmon` во время теста. Найди:
- BR/EDR: L2CAP `Connection_Request` (signaling), `Connection_Response`, `Configuration_Request`, `Configuration_Response`.
- LE CoC: `L2CAP LE Credit Based Connection Request` (code 0x14), `Response`, `Flow Control Credit Ind` (0x16).
- Данные на динамическом CID.

### 6. MTU experiment

Установи разные MTU (64, 512, 1024, 65535). Передавай блоки больше MTU — наблюдай fragmentation на ACL уровне (PB Flag, `btmon`).

### 7. ERTM (BR/EDR)

ERTM (Enhanced Retransmission Mode) — полезен при ненадёжной связи. Включи:

```c
struct l2cap_options opts;
socklen_t olen = sizeof(opts);
getsockopt(srv, SOL_L2CAP, L2CAP_OPTIONS, &opts, &olen);   // остальные поля не трогаем
opts.mode = L2CAP_MODE_ERTM;
// + max_tx, fcs, txwin_size
setsockopt(srv, SOL_L2CAP, L2CAP_OPTIONS, &opts, sizeof(opts));   // до listen()/connect()
```

В `btmon` увидишь S-frames, I-frames.

## Критерии успеха

- BR/EDR L2CAP сервер принимает, эхо-отправляет.
- LE CoC сервер делает то же на LE.
- В `btmon`-логе видно полную L2CAP signaling последовательность.
- При увеличенном MTU данные передаются за меньшее число ACL-пакетов.

## Расширения

- Реализуй streaming mode (unreliable, low-latency) — посмотри latency vs basic.
- Передавай файл (1 МБ) через L2CAP, измерь throughput.
- Сравни с TCP loopback (через bluetooth-emulated stack) — увидишь BT-overhead.

## Ресурсы

- Core Spec Vol 3 Part A.
- BlueZ `tools/l2test.c` — каноничный пример.
- `linux/net/bluetooth/l2cap_sock.c` — kernel-side.

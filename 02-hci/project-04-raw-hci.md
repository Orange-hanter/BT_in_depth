# Проект 04 — Raw HCI socket: своя мини-`hcitool`

## Цель

Реализовать аналог `hcitool` (устаревшего) на современных API: открыть HCI raw socket, послать команды, читать events, реализовать **минимум 5 команд**: `info`, `scan-le`, `connect-le`, `disconnect`, `reset`.

## Что вы изучите

- `AF_BLUETOOTH` socket, `BTPROTO_HCI`, channel `HCI_CHANNEL_RAW` vs `HCI_CHANNEL_USER`.
- HCI filter (`hci_filter`) для фильтрации событий.
- Семантика `HCI_CHANNEL_USER` — exclusive access, отключает kernel-side обработку.
- HCI flow control: `Number_Of_Completed_Packets`.

## Реализация на C

### 1. Skeleton

```c
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <sys/socket.h>
#include <sys/ioctl.h>
#include <bluetooth/bluetooth.h>
#include <bluetooth/hci.h>
#include <bluetooth/hci_lib.h>

static int open_hci(int dev_id, int channel) {
    struct sockaddr_hci addr = {0};
    int s = socket(AF_BLUETOOTH, SOCK_RAW | SOCK_CLOEXEC, BTPROTO_HCI);
    if (s < 0) return -1;
    addr.hci_family = AF_BLUETOOTH;
    addr.hci_dev    = dev_id;
    addr.hci_channel = channel;
    if (bind(s, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        close(s); return -1;
    }
    return s;
}
```

`HCI_CHANNEL_RAW` (0) — параллельно с ядром, видит трафик.
`HCI_CHANNEL_USER` (1) — _exclusive_, ядро отдаёт контроль. Сначала адаптер надо опустить (ioctl `HCIDEVDOWN`), иначе `bind` вернёт `EBUSY`.

### 2. Filter

```c
struct hci_filter flt;
hci_filter_clear(&flt);
hci_filter_set_ptype(HCI_EVENT_PKT, &flt);
hci_filter_set_event(EVT_CMD_COMPLETE, &flt);
hci_filter_set_event(EVT_LE_META_EVENT, &flt);
setsockopt(s, SOL_HCI, HCI_FILTER, &flt, sizeof(flt));
```

### 3. Команда `info`

`Read_Local_Version_Information` через `hci_send_req` (см. [templates/hci-raw.c](../templates/hci-raw.c)).

### 4. Команда `scan-le`

Псевдо-код:

```c
// 1) LE_Set_Scan_Parameters (0x08|0x000b)
//    Scan_Type=Active(1), Interval=0x0010, Window=0x0010, Own_Address_Type=0, Filter_Policy=0
// 2) LE_Set_Scan_Enable (0x08|0x000c) Enable=1, Filter_Duplicates=0
// 3) Цикл: read events, фильтр LE_Meta subevent=0x02 (LE_Advertising_Report)
// 4) Распарсь: Num_Reports, для каждого Report — Type, Addr_Type, Addr, Data_Length, Data, RSSI
// 5) Через N секунд: LE_Set_Scan_Enable Enable=0
```

Используй `hci_send_cmd(s, ogf, ocf, plen, params)`. Для read events — `read(s, buf, sizeof(buf))` с pre-set фильтром.

### 5. Декодировать advertising data

AD-format: `[len][type][data]` повторами.

Главные AD-types (Bluetooth Core Specification Supplement):
- 0x01 Flags
- 0x02/0x03 Incomplete/Complete 16-bit Service Class UUIDs
- 0x04/0x05 Incomplete/Complete 32-bit
- 0x06/0x07 Incomplete/Complete 128-bit
- 0x08/0x09 Shortened/Complete Local Name
- 0x0a TX Power Level
- 0x16 Service Data (16-bit UUID)
- 0x19 Appearance
- 0xff Manufacturer Specific Data

Реализуй декодер этих типов с печатью.

### Если scan не работает

- **`Command Disallowed` (0x0c).** На контроллере BT 5.x ядро само использует extended scan/advertising (0x0041, 0x0042). Смешивать их с legacy-командами `0x000b`/`0x000c` до `HCI_Reset` нельзя. Останови `bluetoothd` и сделай `hciconfig hci0 reset`, возьми `HCI_CHANNEL_USER` с собственным `HCI_Reset` или перейди на extended-команды.
- **Команды проходят, а отчётов нет.** В `HCI_CHANNEL_USER` после `HCI_Reset` событие LE Meta (бит 61) в маске выключено: ядро за тебя контроллер не настраивает. Отправь `Set_Event_Mask` (0x03|0x0001) с включённым битом: `ff ff ff ff ff 1f 00 20`.

Виртуальный контроллер из [lab/](../lab/README.md) не воспроизводит ни то, ни другое: он принимает смешанные команды и отправляет отчёты без маски. Рабочий пример обоих режимов — [check/hci-scan.c](../check/hci-scan.c); сначала напиши свой.

### 6. Команды `connect-le` и `disconnect`

`LE_Create_Connection` (0x08|0x000d):
```
Scan_Interval=0x0010, Scan_Window=0x0010,
Initiator_Filter_Policy=0,
Peer_Address_Type=<type>, Peer_Address=<bdaddr_t>,
Own_Address_Type=0,
Connection_Interval_Min=0x0018, Max=0x0028,
Conn_Latency=0, Supervision_Timeout=0x002a,
Min_CE_Length=0, Max_CE_Length=0
```

Event: `LE_Connection_Complete` (subevent 0x01) даёт `Connection_Handle`.

`Disconnect` (0x01|0x0006): handle + reason (0x13 = Remote User Terminated).

## Критерии успеха

- `./hcitool-mini info` показывает версию controller'а.
- `./hcitool-mini scan-le 10` сканирует 10 секунд, печатает каждое advert с decoded AD.
- `./hcitool-mini connect-le AA:BB:CC:DD:EE:FF public` устанавливает LE-связь, печатает handle.
- `./hcitool-mini disconnect <handle>` корректно закрывает.

## Расширения

- Реализуй `inquiry` (BR/EDR).
- Реализуй `vendor` команду (e.g., Intel `Read_Version` — OGF=0x3f OCF=0x0005, опц.).
- Поддержи `HCI_CHANNEL_USER` режим: down контроллер через ioctl `HCIDEVDOWN`, делай команды в exclusive mode.

## Tips

- При работе с `hci_send_req` libbluetooth установит filter за тебя и подождёт response. Это удобно, но скрывает механику. Для обучения — раз сделай руками без `hci_send_req`.
- `dmesg | grep -iE 'hci|bt' | tail -20` после твоих команд иногда показывает kernel-side реакцию.

## Ресурсы

- `bluez/tools/hcitool.c` — устаревший, но образцовый.
- `bluez/client/mgmt.c` — команды `btmgmt`, современный аналог.
- `linux/net/bluetooth/hci_sock.c` — kernel side socket.

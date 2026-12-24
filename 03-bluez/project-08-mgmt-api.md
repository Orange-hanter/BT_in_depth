# Проект 08 — Прямая работа с mgmt-сокетом из C

## Цель

Обойти `bluetoothd` и `bluetoothctl`. Открыть mgmt-сокет напрямую, послать команды, читать events. Эта техника нужна для самописных стеков, headless систем, embedded.

## Что вы изучите

- mgmt-протокол: формат пакета (Opcode + Length + Index + Params).
- `HCI_CHANNEL_CONTROL` (mgmt-канал на BTPROTO_HCI socket).
- Главные команды: `Read_Management_Version_Information`, `Read_Controller_Index_List`, `Set_Powered`, `Start_Discovery`, `Pair_Device`, ...
- mgmt events: `Index_Added`, `Device_Found`, `New_Settings`, ...

## Окружение

- Структуры — из `bluez/lib/bluetooth/mgmt.h` (скопируй в проект: в UAPI ядра и в `libbluetooth-dev` этого заголовка нет).
- Документация: `bluez/doc/mgmt-protocol.rst` (раньше — `doc/mgmt-api.txt`).

## Формат

```
struct mgmt_hdr {
    uint16_t opcode;   // little-endian
    uint16_t index;    // адаптер index или 0xFFFF "non-controller"
    uint16_t len;      // длина params
} __attribute__((packed));
// затем params
```

События:
```
struct mgmt_evt_hdr {
    uint16_t event;
    uint16_t index;
    uint16_t len;
};
```

## Этапы

### 1. Открытие сокета

```c
#include <bluetooth/bluetooth.h>
#include <bluetooth/hci.h>

int mgmt_open(void)
{
    int s = socket(AF_BLUETOOTH, SOCK_RAW | SOCK_CLOEXEC, BTPROTO_HCI);
    if (s < 0) return -1;
    struct sockaddr_hci addr = {
        .hci_family = AF_BLUETOOTH,
        .hci_dev = HCI_DEV_NONE,           // 0xFFFF
        .hci_channel = HCI_CHANNEL_CONTROL,
    };
    if (bind(s, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        close(s); return -1;
    }
    return s;
}
```

Note: для mgmt-сокета нужен `CAP_NET_ADMIN`. Запускай `sudo` или `setcap cap_net_admin+ep`.

### 2. Послать команду + прочитать event(ы)

```c
int mgmt_send(int s, uint16_t opcode, uint16_t index,
              const void *params, size_t plen)
{
    uint8_t buf[sizeof(struct mgmt_hdr) + 512];   // хватит для команд этого проекта
    if (plen > 512) { errno = EMSGSIZE; return -1; }
    struct mgmt_hdr *h = (void *)buf;
    h->opcode = htobs(opcode);
    h->index  = htobs(index);
    h->len    = htobs(plen);
    if (plen) memcpy(buf + sizeof(*h), params, plen);
    return write(s, buf, sizeof(*h) + plen);
}

int mgmt_read(int s, void *buf, size_t cap)
{
    return read(s, buf, cap);
}
```

### 3. Главные опкоды

| Opcode | Имя                                  |
| ------ | ------------------------------------ |
| 0x0001 | Read_Management_Version              |
| 0x0002 | Read_Management_Supported_Commands   |
| 0x0003 | Read_Controller_Index_List           |
| 0x0004 | Read_Controller_Information          |
| 0x0005 | Set_Powered                          |
| 0x0006 | Set_Discoverable                     |
| 0x0007 | Set_Connectable                      |
| 0x0008 | Set_Fast_Connectable                 |
| 0x0009 | Set_Bondable                         |
| 0x000a | Set_Link_Security                    |
| 0x000b | Set_SSP                              |
| 0x000d | Set_LE                               |
| 0x000e | Set_Device_Class                     |
| 0x000f | Set_Local_Name                       |
| 0x0014 | Disconnect                           |
| 0x0018 | Set_IO_Capability                    |
| 0x0019 | Pair_Device                          |
| 0x001a | Cancel_Pair_Device                   |
| 0x001b | Unpair_Device                        |
| 0x001c | User_Confirmation_Reply              |
| 0x001e | User_Passkey_Reply                   |
| 0x0023 | Start_Discovery                      |
| 0x0024 | Stop_Discovery                       |
| 0x002f | Set_Privacy                          |
| 0x0033 | Add_Device                           |
| 0x003a | Start_Service_Discovery              |
| 0x003e | Add_Advertising                      |
| 0x0045 | Set_PHY_Configuration                |

Полный список — в `doc/mgmt-protocol.rst`, числа — в `lib/bluetooth/mgmt.h` (`MGMT_OP_*`).

### 4. Главные events

| Code   | Имя                                |
| ------ | ---------------------------------- |
| 0x0001 | Command_Complete                   |
| 0x0002 | Command_Status                     |
| 0x0003 | Controller_Error                   |
| 0x0004 | Index_Added                        |
| 0x0005 | Index_Removed                      |
| 0x0006 | New_Settings                       |
| 0x0007 | Class_Of_Device_Changed            |
| 0x0008 | Local_Name_Changed                 |
| 0x0009 | New_Link_Key                       |
| 0x000a | New_Long_Term_Key                  |
| 0x000b | Device_Connected                   |
| 0x000c | Device_Disconnected                |
| 0x000d | Connect_Failed                     |
| 0x000e | PIN_Code_Request                   |
| 0x000f | User_Confirmation_Request          |
| 0x0010 | User_Passkey_Request               |
| 0x0011 | Authentication_Failed              |
| 0x0012 | Device_Found                       |
| 0x0013 | Discovering                        |
| 0x0014 | Device_Blocked                     |
| 0x0015 | Device_Unblocked                   |
| 0x0016 | Device_Unpaired                    |
| 0x0017 | Passkey_Notify                     |
| 0x0018 | New_Identity_Resolving_Key         |
| 0x0019 | New_Signature_Resolving_Key        |

### 5. Минимальная программа

```c
int main(void)
{
    int s = mgmt_open();
    if (s < 0) { perror("mgmt_open"); return 1; }

    // Read_Management_Version
    mgmt_send(s, 0x0001, 0xFFFF, NULL, 0);

    // Read_Controller_Index_List
    mgmt_send(s, 0x0003, 0xFFFF, NULL, 0);

    // Power on controller 0
    uint8_t on = 1;
    mgmt_send(s, 0x0005, 0x0000, &on, 1);

    // Запусти LE discovery
    uint8_t addr_type_le = 0x06;   // bredr=0x01 | le_public=0x02 | le_random=0x04
    mgmt_send(s, 0x0023, 0x0000, &addr_type_le, 1);

    uint8_t buf[1024];
    for (;;) {
        ssize_t n = mgmt_read(s, buf, sizeof(buf));
        if (n < 6) break;
        // парсь как struct mgmt_evt_hdr + params
        printf("event: 0x%02x%02x len=%zd\n", buf[1], buf[0], n);   // little-endian
    }
    close(s);
    return 0;
}
```

### 6. Pair_Device программно

```c
struct mgmt_cp_pair_device {
    bdaddr_t addr;
    uint8_t  addr_type;   // 0x00 BR/EDR, 0x01 LE Public, 0x02 LE Random
    uint8_t  io_cap;
} __attribute__((packed));
```

Опкод 0x0019 (не перепутай с 0x001B — это `Unpair_Device`, он удалит bond). Ответ — `Command_Complete` для `Pair_Device`.

### 7. Сравнение с bluetoothctl

Запусти `btmon` и:
1. `bluetoothctl pair AA:..`.
2. Своя программа с тем же опкодом.

Должна быть _одна и та же_ последовательность HCI commands в эфире.

## Критерии успеха

- Программа без `bluetoothd` (можно его остановить!) выполняет: power on, discover, pair, disconnect.
- Корректный parsing events.
- Работает без race conditions при ожидании Command_Complete на конкретный opcode.

## Расширения

- Реализуй маленькую event loop: послать команду, ждать соответствующий Command_Complete по opcode-matching.
- Поддержи parsing `Device_Found` event с advertising data полностью.
- Сделай мини-управляющий agent: на `User_Confirmation_Request` и `User_Passkey_Request` отвечай через mgmt-команду `User_Confirmation_Reply` (0x001C) или `User_Passkey_Reply` (0x001E).

## Ресурсы

- `bluez/doc/mgmt-protocol.rst` (полный справочник).
- `bluez/lib/bluetooth/mgmt.h` — структуры.
- `bluez/src/adapter.c` — реальное использование.
- `linux/net/bluetooth/mgmt.c` — kernel side.

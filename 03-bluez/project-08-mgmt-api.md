# Проект 08 — Прямая работа с mgmt-сокетом из C

## Цель

Обойти `bluetoothd` и `bluetoothctl`. Открыть mgmt-сокет напрямую, послать команды, читать events. Эта техника нужна для самописных стеков, headless систем, embedded.

## Что вы изучите

- mgmt-протокол: формат пакета (Opcode + Length + Index + Params).
- `HCI_CHANNEL_CONTROL` (mgmt-канал на BTPROTO_HCI socket).
- Главные команды: `Read_Management_Version_Information`, `Read_Controller_Index_List`, `Set_Powered`, `Start_Discovery`, `Pair_Device`, ...
- mgmt events: `Index_Added`, `Device_Found`, `New_Settings`, ...

## Окружение

- Заголовок `linux/include/uapi/linux/mgmt.h` (или скопируй структуры из `bluez/lib/mgmt.h`).
- Документация: `bluez/doc/mgmt-api.txt`.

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
    uint8_t buf[3 + 65535];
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
| 0x000d | Set_HS                               |
| 0x000e | Set_LE                               |
| 0x0010 | Set_Device_Class                     |
| 0x0011 | Set_Local_Name                       |
| 0x001b | Pair_Device                          |
| 0x001c | Cancel_Pair_Device                   |
| 0x001d | Unpair_Device                        |
| 0x002a | Set_Privacy                          |
| 0x0033 | Start_Service_Discovery              |
| 0x0042 | Set_Phy_Configuration                |

Полный список — в `mgmt-api.txt`.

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
| 0x000c | Device_Found                       |
| 0x000d | Discovering                        |
| 0x000e | Device_Blocked                     |
| 0x000f | Device_Unblocked                   |
| 0x0010 | Device_Unpaired                    |
| 0x0011 | Passkey_Notify                     |
| 0x0012 | New_Identity_Resolving_Key         |
| 0x0013 | New_Signature_Resolving_Key        |
| 0x0017 | New_Long_Term_Key                  |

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
    mgmt_send(s, 0x0033, 0x0000, &addr_type_le, 1);

    uint8_t buf[1024];
    for (;;) {
        ssize_t n = mgmt_read(s, buf, sizeof(buf));
        if (n < 0) break;
        // парсь как struct mgmt_evt_hdr + params
        printf("event: %02x%02x len=%zd\n", buf[0], buf[1], n);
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

Опкод 0x001B. Event response — `Pair_Device` Command_Complete.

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
- Сделай мини-управляющий agent: при `Passkey_Notify` принять / отвергнуть через mgmt-команду `User_Confirmation_Reply` (0x001E) или `User_Passkey_Reply` (0x0020).

## Ресурсы

- `bluez/doc/mgmt-api.txt` (полный справочник).
- `bluez/lib/mgmt.h` — структуры.
- `bluez/src/adapter.c` — реальное использование.
- `linux/net/bluetooth/mgmt.c` — kernel side.

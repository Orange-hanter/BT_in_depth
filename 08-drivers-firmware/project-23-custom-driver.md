# Проект 23 — Свой BT kernel driver

## Цель

Написать минимальный out-of-tree kernel module, регистрирующий «фиктивный» BT controller через `hci_register_dev`. Не для production — для понимания, что должно происходить со стороны driver'а.

## Что вы изучите

- `struct hci_dev` и его жизненный цикл.
- `hci_register_dev`, `hci_unregister_dev`, `hci_free_dev`.
- Callbacks: `open`, `close`, `flush`, `send`, `setup`.
- Подача events «снизу вверх»: `hci_recv_frame`.
- Структура `sk_buff` с HCI-payload'ом.

## Окружение

- Linux 6.6+.
- Kernel headers: `linux-headers-$(uname -r)`.
- Знание modules из Linux In-Depth модуля 06 будет полезно.

## Этапы

### 1. Skeleton

```c
#include <linux/init.h>
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/skbuff.h>
#include <net/bluetooth/bluetooth.h>
#include <net/bluetooth/hci_core.h>

static int fake_open(struct hci_dev *hdev) {
    BT_INFO("fake_open");
    return 0;
}
static int fake_close(struct hci_dev *hdev) { return 0; }
static int fake_flush(struct hci_dev *hdev) { return 0; }

static int fake_send(struct hci_dev *hdev, struct sk_buff *skb)
{
    BT_INFO("fake_send type=%d len=%d", hci_skb_pkt_type(skb), skb->len);
    // host шлёт нам HCI command — мы должны "ответить" event'ом.
    // Если это HCI_Reset (0x0c03) — пошлём Command Complete OK.
    if (hci_skb_pkt_type(skb) == HCI_COMMAND_PKT) {
        struct hci_command_hdr *hdr = (void *)skb->data;
        u16 opcode = le16_to_cpu(hdr->opcode);
        if (opcode == 0x0c03) {
            struct sk_buff *resp = bt_skb_alloc(6, GFP_KERNEL);
            u8 *p;
            if (!resp) return -ENOMEM;   // skb освободит hci_core
            p = skb_put(resp, 6);
            p[0] = 0x0e;       // Command Complete event
            p[1] = 0x04;       // plen
            p[2] = 0x01;       // ncmd
            p[3] = 0x03; p[4] = 0x0c;   // opcode
            p[5] = 0x00;       // status: success
            hci_skb_pkt_type(resp) = HCI_EVENT_PKT;
            hci_recv_frame(hdev, resp);
        }
    }
    kfree_skb(skb);
    return 0;
}

static struct hci_dev *hdev;

static int __init fake_init(void)
{
    hdev = hci_alloc_dev();
    if (!hdev) return -ENOMEM;
    hdev->bus = HCI_VIRTUAL;
    hdev->open  = fake_open;
    hdev->close = fake_close;
    hdev->flush = fake_flush;
    hdev->send  = fake_send;
    if (hci_register_dev(hdev) < 0) {
        hci_free_dev(hdev);
        return -ENODEV;
    }
    return 0;
}

static void __exit fake_exit(void)
{
    hci_unregister_dev(hdev);
    hci_free_dev(hdev);
}

module_init(fake_init);
module_exit(fake_exit);
MODULE_LICENSE("Dual MIT/GPL");
MODULE_AUTHOR("lab");
MODULE_DESCRIPTION("Fake HCI controller");
```

### 2. Сборка

```Makefile
obj-m += fake-bt.o
KDIR := /lib/modules/$(shell uname -r)/build
all:    ; $(MAKE) -C $(KDIR) M=$(CURDIR) modules
clean:  ; $(MAKE) -C $(KDIR) M=$(CURDIR) clean
```

```bash
make
sudo insmod fake-bt.ko
hciconfig          # должен показать hciN (virtual)
```

### 3. Тест

```bash
sudo hciconfig hciN up
sudo btmgmt -i N power on
btmgmt -i N info
```

Должно «работать», насколько minimal-обвязка позволяет.

### 4. Реализуй больше команд

Поддержи `Read_Local_Version`, `Read_BD_ADDR`, `Read_Local_Supported_Commands`. Без них `hciconfig hciN up` завершится таймаутом: ядро ждёт ответ на каждую команду init.

### 5. Bonus: имитируй LE-advertising

Из `fake_send` при получении `LE_Set_Scan_Enable` (0x200c) с enable=1 — каждые 200 мс генерируй `LE_Advertising_Report` event с фиктивным advertiser.

Используй `delayed_work` или `timer`:

```c
static void adv_work_fn(struct work_struct *w);
static DECLARE_DELAYED_WORK(adv_work, adv_work_fn);

static void adv_work_fn(struct work_struct *w) {
    // build LE_Meta + LE_Advertising_Report event skb
    // hci_recv_frame
    schedule_delayed_work(&adv_work, msecs_to_jiffies(200));
}
// в fake_exit() до hci_unregister_dev(): cancel_delayed_work_sync(&adv_work);
```

### 6. Проверь, что bluetoothctl видит

```bash
bluetoothctl
> list
> select <BD_ADDR твоего fake>
> scan le
# должен показать "fake" device
```

## Критерии успеха

- Модуль грузится, `hciconfig hciN` показывает controller.
- `bluetoothd` не падает при работе с fake-controller'ом.
- Реализованы минимум 4 базовых команды.
- bluetoothctl видит fake LE-advertiser при scan.

## Расширения

- Реализуй полноценный «virtual peer»: pair с fake-controller'ом, exchange LTK, encrypted ACL.
- Сделай прокси: fake controller форвардит команды в `/dev/ttyUSB0` (UART) — фактически реализуй `hci_uart` сам.
- Реализуй loopback: два fake-controller'а связаны напрямую (для in-memory тестов).

## Ресурсы

- `linux/drivers/bluetooth/hci_vhci.c` — virtual HCI driver, _твой_ образец.
- `linux/include/net/bluetooth/hci_core.h`.
- BlueZ test framework: `bluez/emulator/` использует hci_vhci.

## Применение

`hci_vhci` (виртуальный драйвер из дерева ядра, `/dev/vhci`) — основа `bluetoothctl` testing framework и emulator. Понимая твой own — можешь модифицировать `hci_vhci` или писать свои emulators для CI.

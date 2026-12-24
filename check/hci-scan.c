/* Проверка проекта 04: LE scan, connect и disconnect сырыми HCI-командами.
 *   hci-scan raw  DEV        — legacy scan через HCI_CHANNEL_RAW рядом с ядром
 *   hci-scan user DEV ADDR   — HCI_CHANNEL_USER: reset, scan до ADDR, connect, disconnect
 */
#include <errno.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <unistd.h>
#include <bluetooth/bluetooth.h>
#include <bluetooth/hci.h>
#include <bluetooth/hci_lib.h>

static int open_hci(int dev_id, int channel)
{
    struct sockaddr_hci addr = {0};
    int s = socket(AF_BLUETOOTH, SOCK_RAW | SOCK_CLOEXEC, BTPROTO_HCI);
    if (s < 0) return -1;
    addr.hci_family = AF_BLUETOOTH;
    addr.hci_dev = dev_id;
    addr.hci_channel = channel;
    if (bind(s, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        int e = errno; close(s); errno = e; return -1;
    }
    return s;
}

/* Ждёт событие не дольше 5 с; subevent < 0 — любое. Возвращает длину параметров или -1. */
static int wait_event(int s, int code, int subevent, uint8_t *params)
{
    uint8_t buf[HCI_MAX_EVENT_SIZE + 1];
    struct pollfd p = { .fd = s, .events = POLLIN };
    struct timespec t0, t;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    for (;;) {
        clock_gettime(CLOCK_MONOTONIC, &t);
        long left = 5000 - (t.tv_sec - t0.tv_sec) * 1000 - (t.tv_nsec - t0.tv_nsec) / 1000000;
        if (left <= 0 || poll(&p, 1, left) <= 0) return -1;
        ssize_t n = read(s, buf, sizeof(buf));
        if (n < 3 || buf[0] != HCI_EVENT_PKT || buf[1] != code) continue;
        if (subevent >= 0 && buf[3] != subevent) continue;
        memcpy(params, buf + 3, n - 3);
        return n - 3;
    }
}

/* Команда с Command_Complete: печатает и возвращает status. */
static int cmd(int s, const char *name, int ogf, int ocf, int plen, void *params)
{
    uint8_t ev[HCI_MAX_EVENT_SIZE];
    if (hci_send_cmd(s, ogf, ocf, plen, params) < 0) { perror(name); return -1; }
    do {
        if (wait_event(s, EVT_CMD_COMPLETE, -1, ev) < 0) { printf("%s: timeout\n", name); return -1; }
    } while ((ev[1] | ev[2] << 8) != cmd_opcode_pack(ogf, ocf));
    printf("%s: status 0x%02x\n", name, ev[3]);
    return ev[3];
}

static int scan_on(int s)
{
    le_set_scan_parameters_cp sp = { .type = 1, .interval = htobs(0x10), .window = htobs(0x10) };
    le_set_scan_enable_cp se = { .enable = 1, .filter_dup = 0 };
    int rc = cmd(s, "LE_Set_Scan_Parameters", OGF_LE_CTL, 0x000b, sizeof(sp), &sp);
    return rc ? rc : cmd(s, "LE_Set_Scan_Enable", OGF_LE_CTL, 0x000c, sizeof(se), &se);
}

int main(int argc, char **argv)
{
    if (argc < 3) return 2;
    int user = !strcmp(argv[1], "user"), dev = atoi(argv[2]);
    uint8_t ev[HCI_MAX_EVENT_SIZE];

    if (user) {
        int s = open_hci(dev, HCI_CHANNEL_USER);
        printf("USER при включённом адаптере: %s\n", s < 0 ? strerror(errno) : "открылся");
        if (s >= 0) close(s);
        int c = socket(AF_BLUETOOTH, SOCK_RAW, BTPROTO_HCI);
        if (ioctl(c, HCIDEVDOWN, dev) < 0) { perror("HCIDEVDOWN"); return 1; }
        close(c);
    }
    int s = open_hci(dev, user ? HCI_CHANNEL_USER : HCI_CHANNEL_RAW);
    if (s < 0) { perror("bind"); return 1; }

    if (!user) {
        struct hci_filter flt;
        hci_filter_clear(&flt);
        hci_filter_set_ptype(HCI_EVENT_PKT, &flt);
        hci_filter_set_event(EVT_CMD_COMPLETE, &flt);
        hci_filter_set_event(EVT_LE_META_EVENT, &flt);
        setsockopt(s, SOL_HCI, HCI_FILTER, &flt, sizeof(flt));
        int rc = scan_on(s);
        if (rc) return 1;
    } else {
        if (argc < 4 || cmd(s, "Reset", OGF_HOST_CTL, OCF_RESET, 0, NULL)) return 1;
        /* после Reset событие LE Meta (бит 61) в маске выключено */
        uint8_t mask[8] = { 0xff, 0xff, 0xff, 0xff, 0xff, 0x1f, 0x00, 0x20 };
        if (cmd(s, "Set_Event_Mask", OGF_HOST_CTL, OCF_SET_EVENT_MASK, 8, mask)) return 1;
        if (scan_on(s)) return 1;
    }

    char addr[18] = "";
    uint8_t type = 0;
    bdaddr_t ba = {0};
    for (int i = 0; i < 50; i++) {
        if (wait_event(s, EVT_LE_META_EVENT, EVT_LE_ADVERTISING_REPORT, ev) < 0) { puts("нет отчётов"); return 1; }
        le_advertising_info *r = (void *)(ev + 2);
        ba2str(&r->bdaddr, addr);
        type = r->bdaddr_type; ba = r->bdaddr;
        printf("ADV %s type %d len %d rssi %d\n", addr, type, r->length, (int8_t)r->data[r->length]);
        if (!user || !strcasecmp(addr, argv[3])) break;
    }
    le_set_scan_enable_cp off = {0};
    if (cmd(s, "LE_Set_Scan_Enable off", OGF_LE_CTL, 0x000c, sizeof(off), &off)) return 1;
    if (!user) return 0;

    le_create_connection_cp cc = {
        .interval = htobs(0x10), .window = htobs(0x10), .peer_bdaddr_type = type, .peer_bdaddr = ba,
        .min_interval = htobs(0x18), .max_interval = htobs(0x28), .supervision_timeout = htobs(0x2a),
    };
    hci_send_cmd(s, OGF_LE_CTL, OCF_LE_CREATE_CONN, sizeof(cc), &cc);
    if (wait_event(s, EVT_LE_META_EVENT, EVT_LE_CONN_COMPLETE, ev) < 0) { puts("connect: timeout"); return 1; }
    uint16_t handle = ev[2] | ev[3] << 8;
    printf("connected: status 0x%02x handle %u\n", ev[1], handle);
    if (ev[1]) return 1;
    disconnect_cp dc = { .handle = htobs(handle), .reason = 0x13 };
    hci_send_cmd(s, OGF_LINK_CTL, OCF_DISCONNECT, sizeof(dc), &dc);
    if (wait_event(s, EVT_DISCONN_COMPLETE, -1, ev) < 0) { puts("disconnect: timeout"); return 1; }
    printf("disconnected: status 0x%02x reason 0x%02x\n", ev[0], ev[3]);
    return ev[0];
}

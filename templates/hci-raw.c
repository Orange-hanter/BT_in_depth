// hci-raw.c — открыть HCI raw socket, послать команду, прочесть event.
// Сборка: cc -O2 -Wall hci-raw.c -o hci-raw -lbluetooth
// Запуск: sudo ./hci-raw
//
// Демонстрирует: HCI_Read_Local_Version (OGF=0x04, OCF=0x0001).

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

int main(int argc, char **argv)
{
    int dev_id = (argc > 1) ? atoi(argv[1]) : hci_get_route(NULL);
    if (dev_id < 0) { perror("hci_get_route"); return 1; }

    int sock = hci_open_dev(dev_id);
    if (sock < 0) { perror("hci_open_dev"); return 1; }

    // Версия libbluetooth предоставляет удобную обёртку hci_send_req.
    struct hci_request rq = {0};
    read_local_version_rp rsp;
    rq.ogf    = OGF_INFO_PARAM;          // 0x04
    rq.ocf    = OCF_READ_LOCAL_VERSION;  // 0x0001
    rq.rparam = &rsp;
    rq.rlen   = sizeof(rsp);

    if (hci_send_req(sock, &rq, 2000) < 0) {
        perror("hci_send_req");
        hci_close_dev(sock);
        return 1;
    }
    if (rsp.status) {
        fprintf(stderr, "command failed: 0x%02x\n", rsp.status);
        hci_close_dev(sock);
        return 1;
    }

    printf("HCI version:  0x%02x\n", rsp.hci_ver);
    printf("HCI revision: 0x%04x\n", rsp.hci_rev);
    printf("LMP version:  0x%02x\n", rsp.lmp_ver);
    printf("Manufacturer: 0x%04x\n", rsp.manufacturer);
    printf("LMP subver:   0x%04x\n", rsp.lmp_subver);

    hci_close_dev(sock);
    return 0;
}

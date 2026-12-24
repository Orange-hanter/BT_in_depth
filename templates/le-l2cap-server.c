// le-l2cap-server.c — LE L2CAP Connection-Oriented Channel server.
// Сборка: cc -O2 -Wall le-l2cap-server.c -o le-l2cap-server -lbluetooth
// Запуск: sudo ./le-l2cap-server
//
// Демонстрирует AF_BLUETOOTH socket типа SOCK_SEQPACKET с BTPROTO_L2CAP.

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/socket.h>

#include <bluetooth/bluetooth.h>
#include <bluetooth/l2cap.h>

#define PSM 0x0083   // LE: 0x0001-0x007F назначает SIG, 0x0080-0x00FF — dynamic

int main(void)
{
    int srv = socket(AF_BLUETOOTH, SOCK_SEQPACKET, BTPROTO_L2CAP);
    if (srv < 0) { perror("socket"); return 1; }

    struct sockaddr_l2 la = {0};
    la.l2_family = AF_BLUETOOTH;
    la.l2_psm    = htobs(PSM);
    la.l2_bdaddr_type = BDADDR_LE_PUBLIC;     // или BDADDR_LE_RANDOM
    bacpy(&la.l2_bdaddr, BDADDR_ANY);

    if (bind(srv, (struct sockaddr *)&la, sizeof(la)) < 0) {
        perror("bind"); return 1;
    }
    if (listen(srv, 5) < 0) { perror("listen"); return 1; }

    printf("listening on LE L2CAP PSM 0x%04x\n", PSM);

    for (;;) {
        struct sockaddr_l2 ra;
        socklen_t alen = sizeof(ra);
        int cli = accept(srv, (struct sockaddr *)&ra, &alen);
        if (cli < 0) { perror("accept"); break; }
        char addr[18];
        ba2str(&ra.l2_bdaddr, addr);
        printf("client %s connected\n", addr);

        char buf[1024];
        for (;;) {
            ssize_t n = read(cli, buf, sizeof(buf));
            if (n <= 0) break;
            // echo back
            if (write(cli, buf, n) != n) { perror("write"); break; }
        }
        close(cli);
        printf("client %s disconnected\n", addr);
    }
    close(srv);
    return 0;
}

// l2cap-echo.c — клиент для проверки templates/le-l2cap-server.c:
// отправляет строку по LE CoC (PSM 0x0083) и ждёт её же в ответ.
// Запуск: l2cap-echo АДРЕС_АДАПТЕРА АДРЕС_СЕРВЕРА
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

#include <bluetooth/bluetooth.h>
#include <bluetooth/l2cap.h>

int main(int argc, char **argv)
{
    if (argc != 3) { fprintf(stderr, "usage: %s local remote\n", argv[0]); return 2; }
    int s = socket(AF_BLUETOOTH, SOCK_SEQPACKET, BTPROTO_L2CAP);
    if (s < 0) { perror("socket"); return 1; }

    struct timeval tv = { .tv_sec = 5 };
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));

    struct sockaddr_l2 a = { .l2_family = AF_BLUETOOTH, .l2_bdaddr_type = BDADDR_LE_PUBLIC };
    str2ba(argv[1], &a.l2_bdaddr);
    if (bind(s, (struct sockaddr *)&a, sizeof(a)) < 0) { perror("bind"); return 1; }
    a.l2_psm = htobs(0x0083);
    str2ba(argv[2], &a.l2_bdaddr);
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) < 0) { perror("connect"); return 1; }

    const char msg[] = "hello over LE CoC";
    char buf[64];
    if (write(s, msg, sizeof(msg)) != sizeof(msg)) { perror("write"); return 1; }
    ssize_t n = read(s, buf, sizeof(buf));
    if (n != sizeof(msg) || memcmp(buf, msg, sizeof(msg))) {
        fprintf(stderr, "echo mismatch: %zd bytes\n", n);
        return 1;
    }
    close(s);
    return 0;
}

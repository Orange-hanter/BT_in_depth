/* Проверка проекта 10: сервер RFCOMM и мост на pty.
 *   rfcomm-pty CLIENT_ADDR SERVER_ADDR CHANNEL
 * Дочерний процесс — сервер с мостом, его pty держит «приложение» (эхо в верхнем регистре). */
#include <ctype.h>
#include <poll.h>
#include <pty.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <termios.h>
#include <unistd.h>
#include <bluetooth/bluetooth.h>
#include <bluetooth/rfcomm.h>

static struct sockaddr_rc rc_addr(const char *a, int ch)
{
    struct sockaddr_rc r = { .rc_family = AF_BLUETOOTH, .rc_channel = ch };
    str2ba(a, &r.rc_bdaddr);
    return r;
}

static void bridge(int a, int b)
{
    struct pollfd p[2] = { { .fd = a, .events = POLLIN }, { .fd = b, .events = POLLIN } };
    char buf[256];
    while (poll(p, 2, 15000) > 0)
        for (int i = 0; i < 2; i++)
            if (p[i].revents) {
                ssize_t n = read(p[i].fd, buf, sizeof(buf));
                if (n <= 0 || write(p[!i].fd, buf, n) != n) return;
            }
}

int main(int argc, char **argv)
{
    if (argc < 4) return 2;
    int ch = atoi(argv[3]);
    struct sockaddr_rc la = rc_addr(argv[2], ch), me = rc_addr(argv[1], 0);
    int srv = socket(AF_BLUETOOTH, SOCK_STREAM, BTPROTO_RFCOMM);
    if (bind(srv, (struct sockaddr *)&la, sizeof(la)) || listen(srv, 5)) { perror("listen"); return 1; }

    pid_t server = fork();
    if (server == 0) {
        int master, slave;
        char name[64];
        struct termios raw;
        if (openpty(&master, &slave, name, NULL, NULL)) { perror("openpty"); _exit(1); }
        tcgetattr(slave, &raw); cfmakeraw(&raw); tcsetattr(slave, TCSANOW, &raw);
        printf("pty at %s\n", name); fflush(stdout);
        if (fork() == 0) {          /* приложение видит обычный serial */
            char c;
            close(master);
            while (read(slave, &c, 1) == 1) { c = toupper((unsigned char)c); if (write(slave, &c, 1) != 1) break; }
            _exit(0);
        }
        close(slave);
        int s = accept(srv, NULL, NULL);
        if (s < 0) { perror("accept"); _exit(1); }
        bridge(s, master);
        _exit(0);
    }

    int cli = socket(AF_BLUETOOTH, SOCK_STREAM, BTPROTO_RFCOMM);
    if (bind(cli, (struct sockaddr *)&me, sizeof(me)) || connect(cli, (struct sockaddr *)&la, sizeof(la))) {
        perror("connect"); kill(server, 15); return 1;
    }
    char buf[7] = "";
    if (write(cli, "hello\n", 6) != 6) return 1;
    for (int n = 0, r; n < 6; n += r)
        if ((r = read(cli, buf + n, 6 - n)) <= 0) { perror("read"); return 1; }
    printf("reply: %s", buf);
    close(cli);
    waitpid(server, NULL, 0);
    return strcmp(buf, "HELLO\n") != 0;
}

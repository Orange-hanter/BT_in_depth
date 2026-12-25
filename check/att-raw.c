/* Проверка проекта 13: ATT поверх L2CAP-сокета, без bluetoothd на стороне клиента.
 *   att-raw АДРЕС_СВОЕГО_АДАПТЕРА АДРЕС_СЕРВЕРА
 * Ищет сервисы и характеристики, намеренно получает ошибки, пишет и читает длинное значение.
 * MTU не согласует: при 23 байтах длинные операции нужны уже для 60 байт.
 * Сервер — templates/gatt-server-skeleton.py, реклама — templates/advertise.py.
 */
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>
#include <bluetooth/bluetooth.h>
#include <bluetooth/l2cap.h>

#define MTU 23
static int s;

static uint16_t le16(const uint8_t *p) { return p[0] | p[1] << 8; }

/* Отправляет запрос и ждёт ответ на него. Вторая сторона тоже может быть клиентом:
 * на её запросы отвечаем Request Not Supported, на indications — подтверждением. */
static int request(const uint8_t *req, int len, uint8_t *rsp)
{
    if (write(s, req, len) != len) { perror("write"); return -1; }
    for (;;) {
        int n = read(s, rsp, MTU);
        if (n <= 0) { perror("read"); return -1; }
        if (rsp[0] == 0x01 || rsp[0] == req[0] + 1) return n;
        if (rsp[0] == 0x1d) {
            uint8_t confirm = 0x1e;
            if (write(s, &confirm, 1) != 1) return -1;
        } else if (!(rsp[0] & 0x41)) {
            uint8_t err[5] = { 0x01, rsp[0], 0, 0, 0x06 };
            if (write(s, err, 5) != 5) return -1;
        }
    }
}

/* Перебирает атрибуты типа type запросом op, печатает ответы.
 * Возвращает handle значения первой характеристики с read, write и notify. */
static uint16_t discover(uint8_t op, uint16_t type)
{
    uint16_t start = 1, found = 0;
    uint8_t r[MTU];
    for (;;) {
        uint8_t q[7] = { op, start & 0xff, start >> 8, 0xff, 0xff, type & 0xff, type >> 8 };
        int n = request(q, sizeof(q), r);
        if (n < 2 || r[0] == 0x01) return found;          /* Attribute Not Found — конец */
        /* Длину записи присылает сервер: ноль зациклил бы разбор, короткая увела бы за буфер */
        if (r[1] < (op == 0x10 ? 6 : 7) || r[1] > n - 2) { puts("неверная длина записи"); return found; }
        uint16_t last = start;
        for (uint8_t *e = r + 2; e + r[1] <= r + n; e += r[1]) {
            int skip = op == 0x10 ? 4 : 5;                /* до UUID: границы или объявление */
            last = op == 0x10 ? le16(e + 2) : le16(e);
            printf("%s 0x%04x uuid ", op == 0x10 ? "service" : "  char", le16(e));
            for (int i = r[1] - 1; i >= skip; i--) printf("%02x", e[i]);
            if (op == 0x08) {
                printf(" properties 0x%02x value 0x%04x", e[2], le16(e + 3));
                if (!found && (e[2] & 0x1a) == 0x1a) found = le16(e + 3);
            }
            puts("");
        }
        if (last < start || last == 0xffff) return found; /* сервер не продвинулся или конец */
        start = last + 1;
    }
}

static void expect_error(const char *name, const uint8_t *q, int len)
{
    uint8_t r[MTU];
    int n = request(q, len, r);
    if (n == 5 && r[0] == 0x01) printf("%s: error 0x%02x\n", name, r[4]);
    else printf("%s: ответ 0x%02x\n", name, n > 0 ? r[0] : 0);
}

static int long_value(uint16_t h)
{
    uint8_t value[60], back[60 + MTU], q[MTU], r[MTU] = {0};
    int n, got = 0, parts = 0;
    for (int i = 0; i < 60; i++) value[i] = i;

    for (int off = 0; off < 60; off += MTU - 5, parts++) {     /* Prepare Write */
        int part = 60 - off < MTU - 5 ? 60 - off : MTU - 5;
        q[0] = 0x16; q[1] = h & 0xff; q[2] = h >> 8; q[3] = off; q[4] = 0;
        memcpy(q + 5, value + off, part);
        n = request(q, 5 + part, r);
        if (n != 5 + part || memcmp(q + 1, r + 1, n - 1)) { puts("long write: эхо не совпало"); return 1; }
    }
    uint8_t exec[2] = { 0x18, 0x01 };
    if (request(exec, 2, r) != 1 || r[0] != 0x19) { printf("execute: error 0x%02x\n", r[4]); return 1; }

    do {                                                        /* Read, затем Read Blob */
        uint8_t rd[5] = { got ? 0x0c : 0x0a, h & 0xff, h >> 8, got, 0 };
        n = request(rd, got ? 5 : 3, r);
        if (n < 1 || r[0] == 0x01) { printf("read at %d: error 0x%02x\n", got, r[4]); return 1; }
        memcpy(back + got, r + 1, n - 1);
        got += n - 1;
    } while (n == MTU && got <= 60);
    int ok = got == 60 && !memcmp(value, back, 60);
    printf("long value: %d prepared writes, read back %d bytes, %s\n", parts, got, ok ? "match" : "MISMATCH");
    return !ok;
}

int main(int argc, char **argv)
{
    if (argc != 3) { fprintf(stderr, "att-raw SRC DST\n"); return 2; }
    struct sockaddr_l2 a = { .l2_family = AF_BLUETOOTH, .l2_cid = htobs(0x0004), .l2_bdaddr_type = BDADDR_LE_PUBLIC };
    struct timeval tv = { .tv_sec = 5 };
    s = socket(AF_BLUETOOTH, SOCK_SEQPACKET, BTPROTO_L2CAP);
    str2ba(argv[1], &a.l2_bdaddr);
    if (bind(s, (struct sockaddr *)&a, sizeof(a)) < 0) { perror("bind"); return 1; }
    str2ba(argv[2], &a.l2_bdaddr);
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) < 0) { perror("connect"); return 1; }
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));

    discover(0x10, 0x2800);
    uint16_t h = discover(0x08, 0x2803);
    if (!h) { puts("нет характеристики с write и notify"); return 1; }
    uint8_t lo = h & 0xff, hi = h >> 8;

    expect_error("read handle 0x0000", (uint8_t[]){ 0x0a, 0x00, 0x00 }, 3);
    expect_error("write to service declaration", (uint8_t[]){ 0x12, 0x01, 0x00, 0xaa }, 4);
    expect_error("start > end", (uint8_t[]){ 0x08, 0x05, 0x00, 0x01, 0x00, 0x03, 0x28 }, 7);
    expect_error("unknown attribute type", (uint8_t[]){ 0x08, 0x01, 0x00, 0xff, 0xff, 0xfe, 0x2a }, 7);
    expect_error("unknown request 0x3e", (uint8_t[]){ 0x3e }, 1);
    expect_error("truncated Read Request", (uint8_t[]){ 0x0a, lo }, 2);
    expect_error("Read Blob past the end", (uint8_t[]){ 0x0c, lo, hi, 0xff, 0x00 }, 5);
    return long_value(h);
}

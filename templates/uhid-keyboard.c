// uhid-keyboard.c — virtual HID keyboard через /dev/uhid.
// Сборка: cc -O2 -Wall uhid-keyboard.c -o uhid-keyboard
// Запуск: sudo modprobe uhid && sudo ./uhid-keyboard       # затем буквы будут "вводиться"
//
// Этот шаблон полезен для модуля 06: понять HID report и uhid-протокол,
// а затем переиспользовать для BT HID hosting (project-17).

#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <linux/uhid.h>
#include <linux/input.h>

static const unsigned char rdesc[] = {
    0x05, 0x01,        // Usage Page (Generic Desktop)
    0x09, 0x06,        // Usage (Keyboard)
    0xA1, 0x01,        // Collection (Application)
    0x05, 0x07,        //   Usage Page (Key Codes)
    0x19, 0xE0,        //   Usage Min (224)
    0x29, 0xE7,        //   Usage Max (231)
    0x15, 0x00,        //   Logical Min (0)
    0x25, 0x01,        //   Logical Max (1)
    0x75, 0x01,        //   Report Size (1)
    0x95, 0x08,        //   Report Count (8)
    0x81, 0x02,        //   Input (Data, Variable, Absolute) — modifiers
    0x95, 0x01,        //   Report Count (1)
    0x75, 0x08,        //   Report Size (8)
    0x81, 0x01,        //   Input (Constant) — reserved
    0x95, 0x06,        //   Report Count (6)
    0x75, 0x08,        //   Report Size (8)
    0x15, 0x00,
    0x26, 0xFF, 0x00,  //   Logical Max (255): в один байт не влезает, 0x25 0xFF = -1
    0x05, 0x07,
    0x19, 0x00,
    0x29, 0xFF,
    0x81, 0x00,        //   Input (Data, Array) — keycodes
    0xC0               // End Collection
};

static int uhid_write(int fd, const struct uhid_event *ev)
{
    ssize_t n = write(fd, ev, sizeof(*ev));
    if (n != sizeof(*ev)) { perror("write uhid"); return -1; }
    return 0;
}

static int create(int fd)
{
    struct uhid_event ev = {0};
    ev.type = UHID_CREATE2;
    strcpy((char *)ev.u.create2.name, "lab-virt-kbd");
    memcpy(ev.u.create2.rd_data, rdesc, sizeof(rdesc));
    ev.u.create2.rd_size = sizeof(rdesc);
    ev.u.create2.bus     = BUS_USB;
    ev.u.create2.vendor  = 0x1d6b;
    ev.u.create2.product = 0x0001;
    ev.u.create2.version = 0;
    ev.u.create2.country = 0;
    return uhid_write(fd, &ev);
}

static int send_input(int fd, unsigned char modifier, unsigned char key)
{
    struct uhid_event ev = {0};
    ev.type = UHID_INPUT2;
    ev.u.input2.size = 8;
    ev.u.input2.data[0] = modifier;
    ev.u.input2.data[1] = 0;
    ev.u.input2.data[2] = key;
    return uhid_write(fd, &ev);
}

int main(void)
{
    int fd = open("/dev/uhid", O_RDWR | O_CLOEXEC);
    if (fd < 0) { perror("open /dev/uhid"); return 1; }
    if (create(fd)) return 1;
    sleep(1);  // даём ядру создать устройство

    // Нажать и отпустить 'a' (keycode 0x04) три раза с интервалом 500мс
    for (int i = 0; i < 3; i++) {
        send_input(fd, 0, 0x04);
        usleep(80 * 1000);
        send_input(fd, 0, 0x00);
        usleep(420 * 1000);
    }
    struct uhid_event ev = { .type = UHID_DESTROY };
    uhid_write(fd, &ev);
    close(fd);
    return 0;
}

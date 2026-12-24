# Проект 15 — Виртуальная клавиатура через `/dev/uhid`

## Цель

Понять HID Report Descriptor и `/dev/uhid` API на примере виртуальной клавиатуры. Это база для всех HID-проектов: позже в project-17 эта же техника использует BT как input transport.

## Что вы изучите

- HID 1.11 spec: Report Descriptor синтаксис (item tags, usage pages).
- `/dev/uhid`: `UHID_CREATE2`, `UHID_INPUT2`, `UHID_OUTPUT`, `UHID_FEATURE`.
- Жизненный цикл HID device в Linux: create → events → destroy.
- input subsystem: как `evdev` интерпретирует HID reports.

## Реализация

См. готовый шаблон [templates/uhid-keyboard.c](../templates/uhid-keyboard.c). Расширяй:

### 1. Расширенный Report Descriptor

Добавь Numeric keypad, modifiers, multimedia keys:

```c
0x05, 0x0C,                    // Usage Page (Consumer)
0x09, 0x01,                    // Usage (Consumer Control)
0xA1, 0x01,                    // Collection (Application)
   0x09, 0xCD,                 //   Usage (Play/Pause)
   0x09, 0xB5,                 //   Usage (Scan Next Track)
   ...
0xC0
```

Hint: https://www.usb.org/sites/default/files/hut1_4.pdf — USB HID Usage Tables.

### 2. Output reports

LEDs (Caps Lock, Num Lock) — это _output_ reports от host'а к keyboard.

В Report Descriptor:
```c
0x05, 0x08,        // Usage Page (LEDs)
0x19, 0x01,        // Usage Min (Num Lock)
0x29, 0x05,        // Usage Max (Kana)
0x95, 0x05,        // Report Count (5)
0x75, 0x01,        // Report Size (1)
0x91, 0x02,        // Output (Data, Variable, Absolute)
0x95, 0x01,        // Report Count (1)
0x75, 0x03,        // Report Size (3)
0x91, 0x01,        // Output (Constant) — padding
```

В user-space слушай `UHID_OUTPUT`:

```c
struct uhid_event ev;
read(fd, &ev, sizeof(ev));
if (ev.type == UHID_OUTPUT) {
    uint8_t led_state = ev.u.output.data[0];
    // bit 0 = Num Lock, bit 1 = Caps Lock, ...
}
```

### 3. GET_FEATURE / SET_FEATURE

Feature reports — для конфигурации. Host шлёт `UHID_GET_REPORT`, user-space отвечает `UHID_GET_REPORT_REPLY`.

### 4. Тестирование

После запуска:
```bash
sudo ./uhid-keyboard &
ls /dev/input/event*       # должен появиться новый
sudo evtest /dev/input/eventNEW
# твоя программа должна "печатать" символы
```

Открой текстовый редактор, поставь фокус. Запусти заново — увидишь ввод.

### 5. Multi-finger mouse

В bonus, сделай Pointer-устройство:

```c
0x05, 0x01,        // Usage Page (Generic Desktop)
0x09, 0x02,        // Usage (Mouse)
0xA1, 0x01,        // Collection (Application)
   0x09, 0x01,     // Usage (Pointer)
   0xA1, 0x00,     // Collection (Physical)
      0x05, 0x09,  //   Usage Page (Button)
      0x19, 0x01,
      0x29, 0x03,
      0x15, 0x00, 0x25, 0x01,
      0x95, 0x03, 0x75, 0x01,
      0x81, 0x02,  //   Input (Buttons)
      0x95, 0x01, 0x75, 0x05,
      0x81, 0x01,  //   Padding
      0x05, 0x01,
      0x09, 0x30,  //   Usage X
      0x09, 0x31,  //   Usage Y
      0x15, 0x81, 0x25, 0x7F,
      0x75, 0x08, 0x95, 0x02,
      0x81, 0x06,  //   Input (X, Y relative)
   0xC0,
0xC0
```

Двигай курсор:
```c
data[0] = 0;     // buttons
data[1] = 5;     // dx
data[2] = 0;     // dy
```

## Критерии успеха

- Виртуальная клавиатура «вводит» текст в любое приложение.
- LED-events приходят (попробуй Num Lock включить — system шлёт output).
- Виртуальная мышь двигает курсор.
- Можешь объяснить любой байт в Report Descriptor.

## Расширения

- Распарсь Report Descriptor из реальной BT-клавиатуры (project-16) и воспроизведи через uhid.
- Имитируй BT-клавиатуру «mistake»: посылай ghost key events, чтобы воспроизвести баг на специфической оси.

## Ресурсы

- HID 1.11 spec (USB-IF).
- HID Usage Tables 1.4.
- `Documentation/hid/uhid.rst` в kernel.
- `samples/uhid/uhid-example.c` в kernel.
- https://eleccelerator.com/usbdescreqparser/.

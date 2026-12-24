# Ответы: 06-hid

Сначала ответь сам на вопросы из [checkpoint.md](checkpoint.md), потом сверься.

**1. Чем HID Profile отличается от HOGP по транспорту?**

HID Profile — BR/EDR: два L2CAP-канала, дескриптор в SDP. HOGP — LE: характеристики GATT-сервиса 0x1812, reports приходят как notifications.

**2. Какие L2CAP PSM использует BR/EDR HID?**

0x0011 — HID Control, 0x0013 — HID Interrupt.

**3. Какие GATT characteristics обязательны для HOGP?**

В HID Service обязательны Report Map (0x2A4B), HID Information (0x2A4A), HID Control Point (0x2A4C). Данные идут через Report (0x2A4D) с дескриптором Report Reference. Protocol Mode (0x2A4E) и Boot Reports нужны клавиатурам и мышам с Boot Protocol. HOGP также требует Battery и Device Information.

**4. Что такое Report Descriptor? Где он живёт в BlueZ-стеке?**

Описание формата reports: какие биты что означают. В BR/EDR лежит в SDP-записи (`HIDDescriptorList`, 0x0206), в HOGP — в Report Map. `bluetoothd` читает его и передаёт ядру в `UHID_CREATE2`; дальше он виден в `/sys/class/hidraw/hidrawN/device/report_descriptor`.

**5. Зачем нужен hidraw в дополнение к evdev?**

evdev отдаёт уже разобранные события клавиш и осей. hidraw — исходные reports, включая vendor-specific, и позволяет отправлять Output и Feature reports: подсветка, DPI, батарея.

**6. Что делает kernel-модуль `hidp`?**

Реализует BR/EDR HID в ядре: получает от `bluetoothd` два L2CAP-сокета и создаёт HID-устройство. Используется при `UserspaceHID=false`; иначе то же делает `bluetoothd` через uhid.

**7. Чем `/dev/uhid` отличается от `/dev/hidg*` (USB HID gadget)?**

uhid создаёт HID-устройство внутри этого же ядра, а транспортом служит программа. `/dev/hidg*` делает компьютер USB-клавиатурой для другого хоста, к которому он подключён кабелем.

**8. Чем sniff mode помогает мышиной latency?**

Не помогает: sniff экономит батарею, а задержку только ограничивает сверху величиной sniff interval. Для мыши выбирают короткий интервал, например 11.25 мс, и задержка остаётся приемлемой. Без sniff задержка ниже, расход выше.

**9. Что такое LE Connection Update procedure и кому она полезна?**

Изменение interval, latency и timeout без разрыва связи. Peripheral просит через L2CAP Connection Parameter Update Request или LL Connection Parameter Request, решает central. Нужна устройствам, которым то важна скорость, то батарея: мышь в движении и в покое.

**10. Что такое HID-BPF (Linux 6.3+)?**

Механизм, который подключает BPF-программы к HID-устройству: можно исправить report descriptor или менять reports без сборки модуля ядра.

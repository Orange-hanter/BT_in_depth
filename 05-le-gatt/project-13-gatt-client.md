# Проект 13 — GATT-клиент: Heart Rate / Battery / Custom

## Цель

Реализовать GATT-клиента на трёх уровнях абстракции:
1. `bleak` (high-level Python).
2. BlueZ D-Bus (`dbus-fast`) — средний.
3. raw L2CAP + ATT (C) — низкий.

Сравнить, что каждая абстракция показывает / скрывает.

## Что вы изучите

- ATT opcodes полностью.
- MTU exchange.
- GATT discovery: Read_By_Group_Type → services, Find_Information → descriptors.
- Read / Write / Long Read / Reliable Write.
- Notifications / Indications: CCC (0x2902 dscr write).
- Long values: pagination через offset.
- Authorization errors.

## Этапы

### 1. High-level через bleak

См. `templates/gatt-client-skeleton.py`. Расширь:
- Подключение по device name (а не только адресу).
- Полный print всех services/characteristics/descriptors с их UUID и flags.
- При обнаружении HRM (0x180D) — подписаться на 0x2A37 (Heart Rate Measurement) и парсить flags + value.
- При обнаружении Battery (0x180F) — прочесть 0x2A19.

Heart Rate Measurement формат:
```
Byte 0: flags
  bit 0: heart-rate value format (0=uint8, 1=uint16)
  bit 1-2: sensor contact status
  bit 3: energy expended present
  bit 4: RR interval present
Byte 1+: HR value
```

### 2. Средний — BlueZ D-Bus

```python
from dbus_fast.aio import MessageBus
from dbus_fast import BusType, Variant

async def gatt_explore(bus, dev_path):
    intro = await bus.introspect("org.bluez", dev_path)
    dev = bus.get_proxy_object("org.bluez", dev_path, intro).get_interface("org.bluez.Device1")
    await dev.call_connect()

    # ждём ServicesResolved=True
    # ...

    om = bus.get_proxy_object("org.bluez", "/", await bus.introspect("org.bluez", "/")) \
            .get_interface("org.freedesktop.DBus.ObjectManager")
    objs = await om.call_get_managed_objects()

    # дочерние объекты dev_path
    for path, ifaces in objs.items():
        if not path.startswith(dev_path):
            continue
        for iface, props in ifaces.items():
            print(f"{path} -> {iface}")
            for k, v in props.items():
                print(f"  {k} = {v.value}")
```

Найди характеристику с notify, subscribe через `StartNotify()`, читай PropertiesChanged для свойства `Value`.

### 3. Низкий — raw L2CAP + ATT

L2CAP уже умеешь (модуль 04). Открой LE L2CAP с CID 0x0004 (ATT fixed CID): тот же `BTPROTO_L2CAP`-сокет, но вместо PSM задаётся `l2_cid`. Останови `bluetoothd`, иначе ATT-канал этого устройства займёт он.

```c
// На LE-соединении:
int s = socket(AF_BLUETOOTH, SOCK_SEQPACKET, BTPROTO_L2CAP);
struct sockaddr_l2 la = {
    .l2_family = AF_BLUETOOTH,
    .l2_cid = htobs(0x0004),       // ATT CID
    .l2_bdaddr_type = BDADDR_LE_PUBLIC,
};
bacpy(&la.l2_bdaddr, BDADDR_ANY);
bind(s, ...);

struct sockaddr_l2 ra = { ... peer ... };
connect(s, ...);
```

Шлёшь ATT-PDU:
- `[02 MTU_lo MTU_hi]` = Exchange MTU Request (op 0x02).
- `[10 01 00 ff ff 00 28]` (все поля little-endian) = Read By Group Type, start_handle=0x0001, end_handle=0xFFFF, type=0x2800 (Primary Service).

Парсь Read_By_Group_Type_Response — список услуг.
Дальше для каждой — `Read_By_Type` (0x08, type=0x2803) для characteristics и `Find_Information` (0x04) для descriptors.

### 4. Сравнение слоёв

В `comparison.md` опиши:
- Что bleak делает за тебя (discovery, MTU, CCC management).
- Что D-Bus уровень оставляет тебе (subscribe handling, ConnectProfile).
- Что raw уровень показывает (каждый PDU байт-за-байт).

### 5. Реальный custom GATT

Если есть nRF/ESP32: прошей simple GATT example. Подключись клиентом, прочти.

Если нет — найди ближайший LE-таг (MiBand, фитнес-браслет) и сделай read его публичных характеристик.

### 6. Ошибки ATT намеренно

Отправь своим raw-клиентом неверные запросы. Сначала предскажи код ошибки, потом проверь:

| Запрос | Ожидание | Получено |
|---|---|---|
| Read, handle 0x0000 | | |
| Write в объявление сервиса (handle 0x0001) | | |
| Read By Type, начальный handle больше конечного | | |
| Read By Type с несуществующим типом | | |
| Неизвестный opcode 0x3E | | |
| Read Request длиной 2 байта вместо 3 | | |
| Read Blob со смещением за концом значения | | |

Коды перечислены в [TROUBLESHOOTING.md](../TROUBLESHOOTING.md) и в Vol 3 Part F, раздел 3.4.1.

Вторая сторона тоже может отправлять запросы: `bluetoothd` ищет сервисы и у тебя. Если на них не отвечать, через 30 секунд он сочтёт связь неисправной. Минимальный ответ — `Request Not Supported` (0x06), а на indication — `Handle Value Confirmation`.

### 7. Длинные значения

При MTU 23 за один запрос проходит 22 байта чтения и 20 байт записи. Запиши и прочитай 60 байт, не меняя MTU:

1. **Запись.** `Prepare Write Request` (0x16) по 18 байт со смещением. Сервер возвращает те же данные, сравни их. Затем `Execute Write Request` (0x18) с флагом 0x01; флаг 0x00 отменяет всё накопленное.
2. **Чтение.** `Read Request` (0x0A), затем `Read Blob Request` (0x0C) со смещением, пока ответ не окажется короче 22 байт.

Сервер должен учитывать `offset` из `options` в `ReadValue`. Если вернуть значение целиком, BlueZ отправит клиенту его начало ещё раз, и данные испортятся без ошибки. Удали обработку `offset` из [templates/gatt-server-skeleton.py](../templates/gatt-server-skeleton.py) и убедись.

С bleak и D-Bus всё это делает `bluetoothd`. Найди те же PDU в `btmon`.

Рабочий пример этапов 3, 6 и 7 — [check/att-raw.c](../check/att-raw.c); сначала напиши свой.

## Критерии успеха

- bleak-клиент читает HRM или Battery успешно.
- D-Bus уровень: subscribe на notification, обрабатывает Value PropertiesChanged.
- raw уровень: выполняет MTU exchange + service discovery, печатает таблицу handle/UUID.
- В `btmon` видишь идентичные ATT-PDU между тремя реализациями.
- Таблица ошибок заполнена, расхождения с предсказанием объяснены.
- 60 байт записаны и прочитаны при MTU 23 без изменений.

## Расширения

- Encrypted characteristic: при попытке read получаешь `Insufficient Encryption`. Запусти pair первым.
- Multi-instance: подключись к 2 LE-устройствам одновременно. Linux поддерживает multiple LE peripheral connections.
- Reliable Write: одним `Execute Write` примени изменения сразу двух характеристик.

## Ресурсы

- Core Spec Vol 3 Part F (ATT) — обязательно.
- Core Spec Vol 3 Part G (GATT).
- bleak docs.
- BlueZ `doc/org.bluez.GattCharacteristic.rst`, `doc/btmon-gatt.rst`.
- `bluez/src/shared/gatt-*.c` — образцовая реализация.

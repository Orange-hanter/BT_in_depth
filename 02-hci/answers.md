# Ответы: 02-hci

Сначала ответь сам на вопросы из [checkpoint.md](checkpoint.md), потом сверься.

**1. Структура HCI command пакета на H4. Все поля.**

`01` (тип), opcode — 2 байта LE (`OGF << 10 | OCF`), длина параметров — 1 байт, параметры (до 255 байт).

**2. Структура HCI event пакета.**

`04` (тип), event code — 1 байт, длина параметров — 1 байт, параметры. У LE-событий код 0x3E, а первый байт параметров — subevent.

**3. Структура ACL пакета. Что такое PB Flag?**

`02` (тип), 2 байта LE: handle (биты 0–11), PB Flag (12–13), BC Flag (14–15), затем длина данных — 2 байта LE и данные. PB Flag говорит, начало это L2CAP PDU или продолжение: 0 — начало (host → controller, LE), 1 — продолжение, 2 — начало (BR/EDR и всё от controller к host).

**4. Что такое CID в L2CAP? Назови 4 фиксированных.**

Номер канала L2CAP. Фиксированные: 0x0001 — signaling BR/EDR, 0x0004 — ATT, 0x0005 — signaling LE, 0x0006 — SMP.

**5. Чем `HCI_CHANNEL_RAW` отличается от `HCI_CHANNEL_USER`?**

`RAW` работает параллельно с ядром: сокет получает копии событий и может отправлять команды, адаптером управляет ядро. `USER` отдаёт адаптер процессу целиком: `hciN` должен быть выключен, нужен `CAP_NET_ADMIN`, а стек ядра адаптер не трогает.

**6. Что делает `LE_Set_Scan_Parameters` и какие у него ключевые поля?**

Опкод 0x200B, задаёт параметры, но не запускает scan (это `LE_Set_Scan_Enable`, 0x200C). Поля: тип (0 — passive, 1 — active), interval и window в единицах 0.625 мс (window ≤ interval), тип своего адреса, filter policy.

**7. Чем активный scan отличается от пассивного?**

Активный отправляет `SCAN_REQ` и получает `SCAN_RSP` с дополнительными данными; advertiser видит, что его сканируют. Пассивный только слушает.

**8. Структура `LE_Advertising_Report`. Какие поля у каждого report?**

Событие 0x3E, subevent 0x02, `Num_Reports`, затем в каждом отчёте: event type, тип адреса, адрес (6 байт, LE), длина данных, данные (AD-структуры), RSSI (1 байт со знаком, 127 — неизвестен).

**9. Что такое flow control в HCI? Зачем нужен `Number_Of_Completed_Packets`?**

Буферы контроллера ограничены. Host узнаёт их число и размер через `Read_Buffer_Size` / `LE_Read_Buffer_Size` и не отправляет больше. `Number_Of_Completed_Packets` сообщает, сколько пакетов ушло в эфир и сколько слотов освободилось. Для команд ту же роль играет `Num_HCI_Command_Packets` в `Command_Complete` и `Command_Status`.

**10. От какой даты отсчитывается timestamp в btsnoop и как перевести его в Unix time?**

От 1 января 0 года, в микросекундах. Unix time = `(ts - 0x00dcddb30f2f8000) / 1_000_000` секунд.

## Мини-задача

Разбор: `01` — command; `0d 20` — opcode 0x200D, `LE_Create_Connection`; `19` — 25 байт параметров.

| Байты | Поле | Значение |
|---|---|---|
| `60 00` | Scan Interval | 0x0060 × 0.625 мс = 60 мс |
| `60 00` | Scan Window | 60 мс, то есть scan непрерывный |
| `00` | Filter Policy | адрес берётся из команды |
| `00` | Peer Address Type | public |
| `aa bb cc dd ee ff` | Peer Address | FF:EE:DD:CC:BB:AA (порядок обратный) |
| `00` | Own Address Type | public |
| `18 00` | Interval Min | 24 × 1.25 = 30 мс |
| `28 00` | Interval Max | 40 × 1.25 = 50 мс |
| `00 00` | Latency | 0 |
| `2a 00` | Supervision Timeout | 42 × 10 = 420 мс |
| `00 00 00 00` | Min/Max CE Length | 0 |

В ответ придёт `Command_Status`, а не `Command_Complete`; затем LE Meta event с `LE_Connection_Complete`.

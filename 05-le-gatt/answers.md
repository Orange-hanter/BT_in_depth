# Ответы: 05-le-gatt

Сначала ответь сам на вопросы из [checkpoint.md](checkpoint.md), потом сверься.

**1. Назови 5 ATT opcode'ов и для чего они.**

`0x02` Exchange MTU Request; `0x10` Read By Group Type Request — поиск сервисов; `0x08` Read By Type Request — поиск характеристик; `0x0A` Read Request; `0x12` Write Request — с ответом; `0x52` Write Command — без ответа; `0x1B` Notification; `0x1D` Indication.

**2. Что такое CCC дескриптор? Какое значение пишется чтобы включить notify?**

Client Characteristic Configuration, UUID 0x2902: подписка конкретного клиента. Для notify пишется 0x0001 (в эфире `01 00`), для indicate — 0x0002. Для bonded-клиента сервер сохраняет значение между соединениями.

**3. Чем notification отличается от indication?**

Indication требует ответа `Confirmation` (0x1E), и до него следующую отправить нельзя. Notification ответа не ждёт. Она быстрее, но сервер не знает, обработал ли её клиент.

**4. Что такое MTU exchange в ATT? Зачем нужен?**

Согласование наибольшего размера ATT PDU: стороны обмениваются значениями, действует меньшее. По умолчанию в LE 23 байта, то есть 20 байт данных в notification. Больший MTU сокращает долю заголовков и число запросов.

**5. Чем active scan отличается от passive?**

Active отправляет `SCAN_REQ` и получает `SCAN_RSP`, passive только слушает.

**6. Что такое RPA и как её резолвить?**

Resolvable Private Address — адрес, который меняется (в BlueZ по умолчанию раз в 15 минут). Состоит из 24 бит `prand` (старшие два — `01`) и 24 бит hash. Владелец IRK вычисляет `ah(IRK, prand)` и сравнивает с hash; IRK передаётся при bonding.

**7. Параметры LE-соединения: Interval, Latency, Supervision Timeout — что значит каждый?**

Interval — период connection events, 7.5 мс – 4 с, шаг 1.25 мс. Latency — сколько событий подряд peripheral вправе пропустить. Supervision Timeout — через сколько времени тишины связь считается потерянной, 100 мс – 32 с, шаг 10 мс; должен быть больше `(1 + Latency) × Interval × 2`.

**8. Что такое Long Read? Какой опкод?**

Чтение значения, которое не помещается в один ответ (`ATT_MTU - 1` байт): `Read Request` (0x0A), затем `Read Blob Request` (0x0C) со смещением, пока ответ не окажется короче максимума.

**9. Чем `AcquireWrite` лучше `WriteValue` для high-throughput?**

Данные идут через сокет, полученный один раз, без D-Bus-сообщения на каждую запись. В эфире это `Write Command`, поэтому ожидания ответа тоже нет.

**10. Какой UUID 0x180F? Какие в нём характеристики обязательные?**

Battery Service. Обязательна одна характеристика — Battery Level (0x2A19), чтение, 1 байт, 0–100 %. Notify необязателен.

# Checkpoint — Модуль 05

## Вопросы

Сверка — [answers.md](answers.md).

1. Назови 5 ATT opcode'ов и для чего они.
2. Что такое CCC дескриптор? Какое значение пишется чтобы включить notify?
3. Чем notification отличается от indication?
4. Что такое MTU exchange в ATT? Зачем нужен?
5. Чем active scan отличается от passive?
6. Что такое RPA и как её резолвить?
7. Параметры LE-соединения: Interval, Latency, Supervision Timeout — что значит каждый?
8. Что такое Long Read? Какой опкод?
9. Чем `AcquireWrite` лучше `WriteValue` для high-throughput?
10. Какой UUID 0x180F? Какие в нём характеристики обязательные?
11. Кто назначает параметры соединения и как их меняет peripheral?
12. Чем ATT_MTU отличается от Data Length?
13. Как клиент узнаёт, что характеристика требует шифрования?
14. Почему после Just Works не читается `encrypt-authenticated-read`?
15. Что увидит central, если peripheral потерял ключ?
16. Как клиент узнаёт, что сервисы изменились?
17. Почему нельзя записать handle характеристики в код клиента?
18. Чем длинная запись отличается от обычной?

## Задачи

- [ ] Scanner на C декодирует AD-types.
- [ ] Linux advertises с custom data, виден на телефоне.
- [ ] GATT-клиент на 3 уровнях абстракции читает HRM/Battery.
- [ ] Свой GATT-сервер с custom service + Battery, виден и работает.
- [ ] Encrypted attribute требует pairing.
- [ ] В логе `btmon` найден запрос peripheral на смену параметров и новый interval.
- [ ] Своя программа разрешает RPA по IRK из файлов BlueZ.
- [ ] Заполнена таблица «метод pairing → доступные характеристики».
- [ ] Scanner разбирает iBeacon и Eddystone-URL.
- [ ] 60 байт записаны и прочитаны при MTU 23 своим raw-клиентом.
- [ ] В логе `btmon` найден Service Changed после изменения сервисов.

## Мини-задача

Сними `btmon`-лог при работе GATT-клиента (project-13). Найди:
1. `Connection_Complete`.
2. ATT `Exchange MTU Request/Response`.
3. ATT `Read_By_Group_Type_Request` (type=0x2800) — primary service discovery.
4. Все Response'ы с услугами.
5. `Read_By_Type_Request` (type=0x2803) — characteristic discovery.
6. CCC write — `0x01 0x00` для notify on.
7. Stream of `Handle_Value_Notification`.

В лог-файле должно быть _всё_ это. Если чего-то нет — твой клиент не делает discovery полностью.

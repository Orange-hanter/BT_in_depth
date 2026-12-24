# Проект 31 — Параметры соединения и скорость

## Цель

1. Увидеть, как central и peripheral договариваются об interval, latency и timeout, и изменить их.
2. Рассчитать предельную скорость LE для разных размеров пакета и PHY.
3. Измерить скорость notifications и объяснить разницу с расчётом.

## Что вы изучите

- `LE_Connection_Update`, `L2CAP Connection Parameter Update Request`.
- `LE_Set_Data_Length`, `LE_Set_PHY`.
- Связь connection interval, ATT_MTU и Data Length.
- `AcquireNotify` на стороне сервера.

## Окружение

| Этапы | Стенд [lab/](../lab/README.md) | Железо |
|---|---|---|
| 1–3, 5 | да | да |
| 4, 6 | нет: `btvirt` отвечает на эти команды `Unknown HCI Command`, эфира в нём нет | два адаптера BT 5.0+ или адаптер и nRF52 / ESP32-C3 |

Прочитай разделы 2–4 в [theory.md](theory.md).

## Этапы

### 1. Что согласовано по умолчанию

Запусти `btmon`, подключись к любому LE-устройству и найди в событии `LE Enhanced Connection Complete` (или `LE Connection Complete`) три параметра. Сравни с настройками central:

```bash
cd /sys/kernel/debug/bluetooth/hci0/      # нужен root
grep . conn_min_interval conn_max_interval conn_latency supervision_timeout
```

Interval — в единицах 1.25 мс, timeout — в единицах 10 мс. Из диапазона min–max выбирает контроллер.

### 2. Peripheral просит другие параметры

На стенде оба адаптера доступны сразу. Задай hci1 (peripheral) диапазон 100–125 мс:

```bash
cd /sys/kernel/debug/bluetooth/hci1/
echo 100 > conn_max_interval              # сначала max: ядро требует min <= max
echo 80 > conn_min_interval
```

Запусти сервер на hci1, подключись с hci0 и найди в `btmon` последовательность:

1. `LE Enhanced Connection Complete` — interval 50 мс, его выбрал central.
2. `Connection Parameter Update Request` от peripheral: min 80, max 100.
3. `Connection Parameter Update Response`: accepted.
4. `LE Connection Update` от central и `LE Connection Update Complete` — interval 100 мс.

Запрос отправляет ядро peripheral, когда interval не попадает в его диапазон.

### 3. Central меняет параметры на ходу

```bash
hcitool con                                # узнай handle
sudo hcitool lecup --handle 42 --min 6 --max 6 --latency 0 --timeout 100
```

`hcitool` считается устаревшим и есть не во всех дистрибутивах. Замена — команда `LE_Connection_Update` (0x08|0x0013) в твоей программе из [проекта 04](../02-hci/project-04-raw-hci.md).

Проверь в `btmon`, что interval стал 7.5 мс. Затем рассчитай наименьший допустимый timeout для interval 1 с и latency 4.

Постоянные значения для central задаются в `/etc/bluetooth/main.conf`, секция `[LE]`: `MinConnectionInterval`, `MaxConnectionInterval`, `ConnectionLatency`, `ConnectionSupervisionTimeout`.

### 4. Data Length и PHY (железо)

Посмотри в `btmon`, согласовал ли контроллер это сам: события `LE Data Length Change` и `LE PHY Update Complete`. Если нет, отправь команды вручную. Здесь handle 42 = `2a 00`:

```bash
sudo hcitool cmd 0x08 0x0022 2a 00 fb 00 48 08       # LE_Set_Data_Length: 251 байт, 2120 мкс
sudo hcitool cmd 0x08 0x0032 2a 00 00 02 02 00 00    # LE_Set_PHY: 2M в обе стороны
```

`Command Status: Success` означает только, что команда принята. Результат — в событии, и второе устройство могло отказаться.

### 5. Поток notifications

Напиши сервер, который по команде клиента отправляет N пакетов подряд, и клиента, который считает скорость и потери. Требования:

- Сервер отдаёт данные через `AcquireNotify` ([проект 14](project-14-gatt-server.md), этап 5), а не через `PropertiesChanged`.
- В начале пакета — его номер, по нему клиент находит потери и нарушения порядка.
- Число пакетов ограничено. `bluetoothd` вычитывает сокет сразу, и при бесконечном потоке очередь растёт в его памяти.
- Скорость считается у клиента, от первого пакета до последнего.

**Проверь размер значения.** В `Handle Value Notification` (0x1B) заголовок 3 байта, поэтому обычно пишут `ATT_MTU - 3`. Но если клиент объявил поддержку, BlueZ отправляет `Handle Multiple Value Notification` (0x23) с заголовком 5 байт. При MTU 247 из 244 байт дойдут 242, и ошибки не будет. Так ведут себя две Linux-машины с BlueZ 5.82. Повтори опыт с `ExchangeMTU = 247` в секции `[GATT]` файла `main.conf`, затем исправь сервер.

Рабочий пример — [check/gatt-stream.py](../check/gatt-stream.py); сначала напиши свой.

### 6. Расчёт и замер (железо)

Один пакет данных занимает в эфире время самого пакета, паузу 150 мкс, пустой пакет-подтверждение и ещё 150 мкс:

```python
def limit_kbps(ll_payload, phy_mbit):
    """Предел для notifications 0x1B без шифрования: один ATT PDU в одном пакете LL."""
    overhead = {1: 1, 2: 2}[phy_mbit] + 4 + 2 + 3        # preamble, access address, header, CRC
    data = (overhead + ll_payload) * 8 / phy_mbit        # мкс
    empty = overhead * 8 / phy_mbit
    value = ll_payload - 4 - 3                           # минус заголовки L2CAP и ATT
    return value * 8 / (data + 150 + empty + 150) * 1000


for payload in (27, 251):
    for phy in (1, 2):
        print(payload, f"{phy}M", round(limit_kbps(payload, phy)), "кбит/с")
```

| Пакет LL | 1M PHY | 2M PHY |
|---|---|---|
| 27 байт | 237 кбит/с | 323 кбит/с |
| 251 байт | 791 кбит/с | 1402 кбит/с |

Это верхняя граница: пакеты идут без перерыва и повторов.

Измерь скорость и заполни таблицу. Меняй по одному параметру:

| Interval | MTU | Data Length | PHY | Расчёт | Замер | Потери |
|---|---|---|---|---|---|---|
| 50 мс | 23 | 27 | 1M | | | |
| 50 мс | 247 | 27 | 1M | | | |
| 50 мс | 247 | 251 | 1M | | | |
| 50 мс | 247 | 251 | 2M | | | |
| 7.5 мс | 247 | 251 | 2M | | | |

Для каждой строки ответь, что ограничивает скорость: длина пакета, число пакетов за event или повторы. Каждый замер повтори три раза: в 2.4 ГГц результат зависит от соседних сетей.

Скорость со стенда в таблицу не записывай. Там она отражает работу процессора: десятки мегабит в секунду.

## Критерии успеха

- В своём логе `btmon` показываешь запрос peripheral, ответ central и новый interval.
- Можешь рассчитать наименьший timeout для любых interval и latency.
- Клиент получает 2000 пакетов из 2000 по порядку.
- Знаешь, почему при MTU 247 доходит 242 байта, и сервер это учитывает.
- На железе: таблица замеров заполнена, расхождение с расчётом объяснено.

## Расширения

- Сравни notifications с `Write Without Response` в обратную сторону.
- Измерь задержку запроса с ответом при interval 7.5, 50 и 400 мс. Сравни с разделом 2 теории.
- Повтори замер через LE CoC ([проект 09](../04-l2cap-sco/project-09-l2cap-server.md)). Там поток ограничивают кредиты, и искусственный предел N не нужен.
- Включи Coded PHY и сравни скорость и дальность.

## Ресурсы

- Core Spec Vol 6 Part B, разделы 4.5 (connection state) и 5.1 (процедуры Link Layer).
- Core Spec Vol 3 Part A, раздел 4.20 — Connection Parameter Update Request.
- `linux/net/bluetooth/l2cap_core.c`, функция `l2cap_le_conn_ready`.

# Ответы: 01-fundamentals

Сначала ответь сам на вопросы из [checkpoint.md](checkpoint.md), потом сверься.

**1. Какая граница между controller и host? Через что они общаются?**

Граница — HCI. Controller отвечает за радио, Link Layer / Link Manager и шифрование эфира; host — за L2CAP, SMP, ATT/GATT, SDP и профили. Общаются пакетами HCI (commands, events, ACL, SCO, ISO) поверх USB, UART или SDIO.

**2. Назови 5 опкодов HCI, которые обязательны для любого pairing'а BR/EDR.**

Со стороны инициатора при SSP: `Create_Connection` (0x0405), `Authentication_Requested` (0x0411), `Link_Key_Request_Negative_Reply` (0x040C — ключа ещё нет), `IO_Capability_Request_Reply` (0x042B), `User_Confirmation_Request_Reply` (0x042C). После них — `Set_Connection_Encryption` (0x0413). В Passkey Entry вместо 0x042C одна из сторон отвечает 0x042E.

**3. Почему LE Secure Connections безопаснее LE Legacy?**

В Legacy ключ STK выводится из TK, а TK — это 0 (Just Works) или 6 цифр. Кто записал pairing, тот подбирает TK и вычисляет ключи. В SC стороны делают ECDH на P-256, и записи эфира для вычисления LTK недостаточно.

**4. Что такое L2CAP CID? Назови 3 фиксированных CID и их назначение.**

Идентификатор логического канала L2CAP внутри одного соединения. Фиксированные: 0x0001 — signaling BR/EDR, 0x0004 — ATT, 0x0005 — signaling LE, 0x0006 — SMP (LE), 0x0007 — SMP (BR/EDR).

**5. Что такое профиль GATT? Какие у него обязательные сервисы?**

Набор сервисов, ролей и правил поведения для сценария: например, Heart Rate Profile задаёт, кто сервер и какие сервисы у него есть. Базовые сервисы любого LE-устройства: GAP (0x1800) с Device Name и Appearance; GATT (0x1801) нужен, если список сервисов может меняться (Service Changed).

**6. Где живёт `bluetoothd`, и что он делает между ядром и приложениями?**

Процесс в user space. Вниз он говорит с ядром через mgmt-сокет и L2CAP/RFCOMM-сокеты, вверх — с приложениями через D-Bus (`org.bluez`). Сам реализует SDP, GATT, сигнализацию профилей и хранит ключи.

**7. Чем `agent NoInputNoOutput` отличается от `agent KeyboardDisplay` по выбору pairing-метода?**

IO capability определяет метод. `NoInputNoOutput` всегда даёт Just Works, без защиты от MITM. `KeyboardDisplay` в паре с устройством, у которого есть экран или клавиатура, даёт Passkey Entry или Numeric Comparison (последний — только в LE SC). В BR/EDR такого значения нет: ядро отправляет `DisplayYesNo`.

**8. Что такое sniff mode в BR/EDR и зачем он нужен мыши/клавиатуре?**

Режим, в котором стороны обмениваются пакетами только в условленные моменты (sniff interval), а между ними радио спит. У мыши и клавиатуры данных мало, зато важен расход батареи.

**9. Где Linux хранит persistent ключи (LTK, LinkKey)?**

В `/var/lib/bluetooth/<адрес адаптера>/<адрес устройства>/info`: секции `[LinkKey]` (BR/EDR), `[LongTermKey]`, `[PeripheralLongTermKey]`, `[IdentityResolvingKey]`. Каталог читает только root.

**10. Почему один BT-чип может работать одновременно как BR/EDR и LE — это один радио или два?**

Радио обычно одно, 2.4 ГГц. Controller делит его по времени между BR/EDR и LE, поэтому активный A2DP может ухудшать LE-scan и наоборот.

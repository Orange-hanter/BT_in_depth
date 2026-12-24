# Ответы: 03-bluez

Сначала ответь сам на вопросы из [checkpoint.md](checkpoint.md), потом сверься.

**1. Какие интерфейсы есть у объекта адаптера `/org/bluez/hci0`?**

У объекта `/org/bluez/hci0`: `Adapter1` (питание, discovery), `GattManager1` (регистрация GATT-сервера), `LEAdvertisingManager1`, `Media1`, `NetworkServer1`, а также стандартные `Properties` и `Introspectable`. Точный набор зависит от версии и включённых плагинов: `busctl introspect org.bluez /org/bluez/hci0`.

**2. Что такое `SetDiscoveryFilter` и зачем нужен?**

Метод `Adapter1`, который задаёт фильтр для `StartDiscovery` этого клиента: `Transport` (`le`, `bredr`, `auto`), `UUIDs`, `RSSI`, `Pathloss`, `DuplicateData`, `Pattern`. Уменьшает число сигналов и позволяет искать только в LE.

**3. Что такое `org.freedesktop.DBus.ObjectManager` и зачем у BlueZ всё через него?**

Интерфейс, который одним вызовом `GetManagedObjects` возвращает все объекты с их свойствами, а сигналами `InterfacesAdded` / `InterfacesRemoved` сообщает об изменениях. Устройства и GATT-атрибуты появляются и исчезают динамически, и клиенту не нужно обходить дерево.

**4. Что такое Agent, какие методы он реализует?**

Объект приложения, к которому `bluetoothd` обращается при pairing. Методы: `RequestPinCode`, `DisplayPinCode`, `RequestPasskey`, `DisplayPasskey`, `RequestConfirmation`, `RequestAuthorization`, `AuthorizeService`, `Cancel`, `Release`.

**5. Чем `KeyboardDisplay` отличается от `DisplayYesNo` capability?**

`DisplayYesNo` показывает число и принимает «да/нет». `KeyboardDisplay` умеет ещё и вводить 6 цифр, поэтому с устройством типа `DisplayOnly` возможен Passkey Entry, а не Just Works.

**6. Что такое mgmt-сокет и чем отличается от raw HCI сокета?**

Сокет управления ядром: операции высокого уровня (`Set_Powered`, `Pair_Device`, `Start_Discovery`), последовательность HCI-команд строит ядро. Через raw HCI ты отправляешь отдельные команды сам, и состояние стека ядра о них не знает.

**7. Какой `HCI_CHANNEL_*` нужен для mgmt?**

`HCI_CHANNEL_CONTROL` (3), bind с `hci_dev = HCI_DEV_NONE`.

**8. Что произойдёт, если `bluetoothd` сломан, а ты используешь mgmt напрямую?**

Pairing и соединения работают, их выполняет ядро. Но на запросы подтверждения отвечаешь ты, ключи из событий `New_Long_Term_Key` / `New_Link_Key` сохраняешь тоже ты, а после перезагрузки загружаешь через `Load_Long_Term_Keys` / `Load_Link_Keys`. SDP, GATT и профилей нет.

**9. Где BlueZ хранит agent registration?**

Только в памяти `bluetoothd`, с привязкой к D-Bus-имени клиента. Клиент отключился от шины — регистрация удалена. На диск ничего не пишется.

**10. Какие capabilities нужны для mgmt-сокета?**

`CAP_NET_ADMIN`. Без неё сокет открывается, но доступны только команды чтения (`Read_Version`, `Read_Index_List`, `Read_Info`), остальные возвращают `Permission Denied`.

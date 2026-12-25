# Глоссарий Bluetooth

## Архитектура и термины Bluetooth Core spec

- **BR/EDR (Basic Rate / Enhanced Data Rate)** — «классический» Bluetooth (с 1999). Для клавиатур, наушников, HFP, A2DP.
- **LE (Low Energy)** — Bluetooth Low Energy (с 4.0, 2010). Для wearable, IoT, GATT-устройств. _Отдельный_ радио-стек.
- **Dual-mode** — устройства, поддерживающие и BR/EDR, и LE одновременно (большинство смартфонов, ноутбуков).
- **Single-mode LE** — только LE (BLE-тэги, sensors).
- **Host vs Controller** — host = «всё, что выше HCI» (стек, профили, приложения); controller = «чип с радио и low-level логикой». Граница — HCI.
- **HCI (Host-Controller Interface)** — стандартный API между хостом и контроллером. _Не_ wire-protocol — это набор commands/events.
- **Транспорт HCI** — физический канал: USB (`H2`), UART (`H4`, `BCSP`, `H5` = 3-wire), SDIO. На Linux у `btusb` транспорт — USB.
- **Profile** — стандартизированный «как использовать» — GAP, GATT, HID, A2DP, HFP, BAP и т.д.

## Уровни стека

- **LMP (Link Manager Protocol)** — внутри контроллера, host не видит. Управляет связями BR/EDR.
- **LL (Link Layer)** — то же для LE. _Тоже_ внутри контроллера.
- **L2CAP (Logical Link Control and Adaptation Protocol)** — транспорт пакетов (поверх ACL). Имеет channels (CID).
- **ACL (Asynchronous Connection-Less)** — поток данных. Все данные приложений идут через ACL/L2CAP.
- **SCO/eSCO (Synchronous Connection-Oriented)** — фиксированный slot голоса для HFP/HSP.
- **ATT (Attribute Protocol)** — поверх L2CAP: в LE на CID 0x0004, в BR/EDR на PSM 0x001F. Простой read/write/notify.
- **GATT (Generic Attribute Profile)** — поверх ATT. Услуги (services), характеристики (characteristics), descriptors.
- **GAP (Generic Access Profile)** — обнаружение, режимы (discoverable/connectable), security (LE Secure Connections).
- **SDP (Service Discovery Protocol)** — поиск сервисов в BR/EDR (в LE заменён на GATT).
- **SMP (Security Manager Protocol)** — bonding/pairing для LE.

## Адреса

- **BD_ADDR** — 48-битный MAC. В BR/EDR — публичный.
- **Public address** — постоянный, с IEEE OUI. Есть и в BR/EDR, и в LE.
- **Random address** — только в LE:
  - **random static** — случайный, но фиксированный после reset.
  - **random private resolvable (RPA)** — меняется каждые ~15 мин, опознаётся по IRK.
  - **random private non-resolvable** — полностью анонимный.
- **IRK (Identity Resolving Key)** — позволяет узнать «реальный» peer за RPA.

## Pairing / Bonding

- **Pairing** — процесс создания shared secret (LTK).
- **Bonding** — pairing + сохранение ключей на обоих сторонах.
- **Just Works** — без ввода/подтверждения. Подвержен MITM.
- **Passkey Entry** — 6-значный код.
- **Numeric Comparison** — подтверждение того же кода с обеих сторон.
- **OOB (Out-Of-Band)** — обмен через NFC/QR.
- **LE Secure Connections** — ECDH-based pairing (с BT 4.2).
- **LE Legacy Pairing** — старый, без ECDH. Не используй для нового.
- **LTK (Long-Term Key)** — основной ключ LE-соединения.
- **STK (Short-Term Key)** — временный, для legacy.
- **CSRK (Connection Signature Resolving Key)** — подпись unauthenticated данных.
- **EDIV/Rand** — идентификатор LTK для re-encryption.

## GATT-понятия

- **Service** — группа характеристик (Heart Rate Service, Battery Service).
- **Characteristic** — атрибут с value, properties (read/write/notify), descriptors.
- **Descriptor** — мета о характеристике (CCC = Client Characteristic Configuration: включает notify/indicate).
- **UUID** — 16-битный для standardized, 128-битный для custom.
- **Handle** — числовой ID характеристики/дескриптора в таблице атрибутов.
- **MTU** — максимальный размер ATT-пакета. Дефолт 23 байта, можно расширить до сотен.
- **Service Changed** — характеристика 0x2A05: сервер сообщает, что часть таблицы атрибутов изменилась.
- **Database Hash** — характеристика 0x2B2A: контрольная сумма таблицы атрибутов для проверки кэша.
- **EATT** — ATT в нескольких каналах L2CAP сразу (с BT 5.2).
- **Indicate vs Notify** — indicate требует ACK от клиента, notify — нет.

## Профили (классические)

- **A2DP (Advanced Audio Distribution Profile)** — стерео-музыка sink/source. SBC обязательный, опц.: AAC, aptX, LDAC.
- **AVRCP (Audio/Video Remote Control)** — pause/play/volume.
- **HFP (Hands-Free Profile)** — звонки, mono-голос через SCO. CVSD или mSBC codec.
- **HSP (Headset Profile)** — предшественник HFP, встречается реже.
- **HID (Human Interface Device Profile)** — клавиатуры/мыши.
- **PAN, OPP, FTP, PBAP, MAP, SAP** — networking, file transfer, phonebook, messages, SIM access.

## Профили LE

- **HOGP (HID over GATT Profile)** — клавиатуры/мыши на LE.
- **GATT Server services** — стандартизированные UUIDs:
  - 0x180F — Battery Service.
  - 0x180D — Heart Rate.
  - 0x180A — Device Information.
  - 0x1812 — HID Service.
- **BAP (Basic Audio Profile)** — LE Audio.
- **PACS** — Published Audio Capabilities Service.
- **ASCS** — Audio Stream Control Service.
- **TMAP, HAP** — Telephony and Media Audio Profile, Hearing Access Profile.
- **CSIP, CCP** — Coordinated Set Identification, Call Control.

## Codec'ы аудио

- **SBC** — Subband Codec, обязательный для A2DP.
- **AAC** — Apple/lossy. Распространён.
- **aptX** (classic, HD, LL, Lossless, Adaptive) — Qualcomm. Часто проприетарный.
- **LDAC** — Sony, hi-res.
- **LC3** — обязательный codec LE Audio; в HFP 1.9 — режим super-wideband (LC3-SWB).
- **LC3plus** — отдельный codec (ETSI), в LE Audio не входит.
- **CVSD** — для SCO (HFP). 8 kHz.
- **mSBC** — wideband для HFP (если поддержано).

## Реализации на Linux

- **BlueZ** — основной стек: kernel (`net/bluetooth/`) + userland (`bluetoothd`, `obexd`, `meshd`).
- **bluetoothd** — главный демон, экспонирует D-Bus API.
- **hci_sock** — `AF_BLUETOOTH`/`BTPROTO_HCI` сокеты для raw HCI.
- **mgmt** — `BTPROTO_HCI` со специальным channel: современный API ядра для команд хосту (вместо устаревшего hci_ioctl).
- **btmon** — современная замена `hcidump`. Парсит HCI и mgmt events.
- **bluetoothctl** — интерактивный CLI поверх D-Bus.
- **btmgmt** — CLI поверх mgmt сокета.
- **rfkill** — управление радио (включить/выключить).

## Транспорты

- **btusb** — kernel-driver для USB BT.
- **hci_uart** — kernel-driver для UART BT. Имеет sub-drivers: `h4`, `bcsp`, `h5`, `qca`, `bcm`, `intel`.
- **btintel, btrtl, btbcm, btqca, btmtk** — vendor-specific helpers для firmware load и quirks.

## Часто встречающиеся ошибки

- **Page Timeout** — peer не отвечает на page (connection attempt) в окне.
- **Authentication Failure (0x05)** — pairing провален.
- **PIN or Key Missing (0x06)** — bonding потерян на одной стороне.
- **Connection Rejected due to Limited Resources (0x0d)** — слот ACL исчерпан.
- **Supervision Timeout** — связь молчит дольше LSTO; разрыв.
- **LMP Response Timeout** — controller не отвечает на LMP в BR/EDR.

## Системные термины Linux BT

- **hciX** — устройство hci0, hci1, ... В `/sys/class/bluetooth/`.
- **dev_class / Class of Device (CoD)** — 24-битный класс устройства.
- **AppearanceID** — 16-битный «class of device» для LE.
- **Major/Minor Service Classes** — структура CoD.
- **LE Whitelist / Filter Accept List** — список «разрешённых» peer для приёма.
- **Privacy Mode** — Network vs Device privacy (когда controller resolves RPA).
- **Connection parameters** — Interval, Latency, Supervision Timeout — управляют LE connection life cycle.
- **Connection event** — окно, в котором central и peripheral обмениваются пакетами; повторяется каждый Interval.
- **Data Length Extension (DLE)** — пакет Link Layer до 251 байта вместо 27 (с BT 4.2). Не путать с ATT_MTU.
- **LE PHY** — режим радио: 1M (обязательный), 2M (быстрее), Coded (дальше). 2M и Coded — с BT 5.0.

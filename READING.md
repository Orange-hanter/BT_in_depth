# Reading list

## Спецификации (★ обязательно)

Все доступны бесплатно на https://bluetooth.com/specifications.

- ★ **Bluetooth Core Specification** 5.4 или новее (номера томов в курсе — по 5.4). 3000+ страниц. _Не_ читать целиком! Читать по необходимости:
  - **Vol 1, Part A** — Architecture. _Прочти полностью._
  - **Vol 3, Part C** — GAP. Pairing / Bonding / Roles.
  - **Vol 3, Part F** — ATT.
  - **Vol 3, Part G** — GATT.
  - **Vol 3, Part H** — SMP.
  - **Vol 4, Part E** — HCI commands & events. Самый используемый раздел.
  - **Vol 6, Part B** — LE Link Layer.
- ★ **Assigned Numbers** (отдельный документ) — все UUIDs, company IDs, codec IDs, manufacturer data. Постоянная справка.
- ☆ **Supplement to the Bluetooth Core Specification (CSS)** — формат AD-types в advertising.

## Профили (по необходимости)

- ★ **HID Profile spec** (BR/EDR HID) и **HOGP** (HID over GATT) — модуль 06.
- ★ **A2DP, AVRCP** — модуль 07.
- ★ **HFP 1.8** — модуль 07.
- ★ **BAP, PACS, ASCS** — LE Audio (модуль 07).
- ☆ **GATT Services** standardized — список на bluetooth.com/specifications/specs.

## Книги

- ★ **Bluetooth Low Energy: The Developer's Handbook** (Robin Heydon). Лучшая книга по LE для разработчиков. Слегка устарела (BT 4.0), но фундамент актуален.
- ★ **Getting Started with Bluetooth Low Energy** (Townsend, Cufí). Короткое введение.
- ☆ **Bluetooth Application Programming with the Java APIs** — несмотря на язык, объясняет профили хорошо.
- ☆ **Wireless Network Hacking Tools** — для модуля 09 (RE).

## Источники по Linux-стеку (BlueZ)

- ★ Дерево исходников ядра, `net/bluetooth/`:
  - `hci_core.c`, `hci_event.c` — обработка HCI.
  - `l2cap_core.c` — L2CAP.
  - `mgmt.c` — current management API.
  - `smp.c` — Security Manager.
- ★ BlueZ репозиторий: https://git.kernel.org/pub/scm/bluetooth/bluez.git
  - `src/` — main daemon.
  - `profiles/` — реализации профилей.
  - `client/` — bluetoothctl.
  - `monitor/` — btmon; `tools/` — btmgmt, btattach, l2test, rctest.
  - `doc/` — D-Bus API, mgmt и разобранные трассы `btmon-*.rst`. Главный справочник.
- ★ Linux BT mailing list архив: https://lore.kernel.org/linux-bluetooth/
- ☆ BlueZ wiki: http://www.bluez.org/

## Доклады и презентации

- ★ Marcel Holtmann (BlueZ maintainer) — все его доклады на LPC (Linux Plumbers).
- ★ FOSDEM Embedded / Realtime: regular BT-talks.
- ☆ Texas Instruments BLE Tutorial videos (объясняют LE концепции лучше учебников).
- ☆ Nordic Semiconductor BLE training — отлично для понимания GATT.

## Vendor docs

- **Intel:** `linux-firmware/intel/` — release notes для каждой версии. https://www.intel.com/content/www/us/en/support/articles/000005511/wireless.html
- **Realtek:** в `linux-firmware`, чаще обновляется community.
- **Broadcom:** `linux-firmware/brcm/`. Patches via `hcd` файлы.
- **Qualcomm/Atheros:** `linux-firmware/qca/`.
- **MediaTek:** `linux-firmware/mediatek/`.

## Reverse engineering

- ★ **InternalBlue** project (Mantz, Heinze) — for Broadcom firmware patching. Лучший образец BT reverse research.
  - https://github.com/seemoo-lab/internalblue
- ★ **frankenstein** project — BT firmware fuzzing.
- ★ **crackle** — расшифровка LE Legacy pairing: https://github.com/mikeryan/crackle
- ☆ Conference talks: Mike Ryan «Bluetooth: With Low Energy comes Low Security» (USENIX), DEFCON BT talks.

## Sniffer hardware документация

- ★ **Ubertooth One** — https://ubertooth.readthedocs.io/ (железо снято с производства)
- ★ **nRF52840 Dongle** + **nRF Sniffer for Bluetooth LE** software.
- ☆ **Ellisys Bluetooth Tracker / Vanguard** — коммерческий, очень хороший.
- ★ **Sniffle** (TI CC1352/CC26x2, например Sonoff CC2652P) — https://github.com/nccgroup/Sniffle.

## Wireshark

- ★ Wireshark BT-dissectors: https://wiki.wireshark.org/Bluetooth
- ★ btsnoop формат — https://fte.com/webhelpii/sodera/Content/Technical_Information/BT_Snoop_File_Format.htm

## Online ресурсы и блоги

- ★ **Punch Through Design blog** (LightBlue creators) — много прикладного.
- ★ **Nordic DevAcademy** — бесплатные курсы.
- ★ **Adafruit BT tutorials** — много прикладного hardware'а.
- ☆ **Texas Instruments BLE Wiki** — гайды от чипмейкера.
- ☆ **Reddit r/bluedev**, **r/Bluetooth**.

## Mailing lists / IRC / Matrix

- `linux-bluetooth@vger.kernel.org` (lore.kernel.org).
- IRC `#bluez` on Libera.
- Matrix `#bluez:matrix.org`.

## Что _не_ читать

- Старые статьи (до 2018) по BLE security — большинство покрывает legacy pairing, неактуально для LE Secure Connections.
- Книги 2010-2015 по «BT programming» — стек существенно поменялся (BlueZ 5 сменил D-Bus API, `hcitool`/`hciconfig` устарели).
- Туториалы «как пользоваться bluetoothctl» — это user-interface, не engineering.

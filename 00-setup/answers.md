# Ответы: 00-setup

Сначала ответь сам на вопросы из [checkpoint.md](checkpoint.md), потом сверься.

**1. Где живут BT firmware-blob'ы в системе?**

В `/lib/firmware/`, каталог зависит от вендора: `intel/` (`ibt-*.sfi`, `*.ddc`), `rtl_bt/`, `brcm/` (`*.hcd`), `qca/`, `mediatek/`. Файлы часто сжаты (`.zst`, `.xz`), ядро распаковывает их само. Какой файл загружен, видно в `dmesg | grep -i bluetooth`.

**2. Чем отличается `bluetoothctl` от `btmgmt` по уровню?**

`bluetoothctl` — клиент `bluetoothd` через D-Bus: устройства, профили, GATT. `btmgmt` работает с ядром через mgmt-сокет (`HCI_CHANNEL_CONTROL`), минуя демон: питание, scan, pairing, настройки контроллера.

**3. Что такое `rfkill` и зачем нужен для BT?**

Механизм ядра, который отключает радиомодули. Soft block снимается командой `rfkill unblock bluetooth`, hard block — аппаратным переключателем или настройкой прошивки. Пока адаптер заблокирован, `power on` не сработает.

**4. Какой systemd-unit отвечает за `bluetoothd`?**

`bluetooth.service`.

**5. Где в `/sys/` представлен контроллер?**

`/sys/class/bluetooth/hci0` — симлинк на устройство на шине. Для USB: `readlink -f /sys/class/bluetooth/hci0/device`.

**6. Зачем для capture в Wireshark нужны capabilities на `dumpcap`?**

Захват требует `CAP_NET_RAW` и `CAP_NET_ADMIN`. Capabilities на `dumpcap` дают их только маленькой программе захвата, и сам Wireshark с сотнями диссекторов не нужно запускать от root.

# Warmup — Модуль 09

## 1. Этика

Прежде чем брать sniffer — определись, что собираешься RE:

- ✅ Твоё собственное устройство — OK.
- ✅ Купленное legitимно устройство для personal use — OK.
- ⚠ Чужое устройство без разрешения — ОЧЕНЬ внимательно с законами вашей страны.
- ❌ Корпоративная инфраструктура без авторизации — не делай.

Никаких атак на чужие устройства, мониторинг чужих сессий и так далее.

## 2. Sniffer hardware

### nRF52840 USB Dongle (~$10)

Самый практичный для LE-sniffing. С Nordic'овским firmware nRF Sniffer for Bluetooth LE.

Установка:
1. Купить nRF52840-Dongle.
2. Скачать «nRF Sniffer for Bluetooth LE» firmware с Nordic.
3. Flash через `nrfutil dfu`.
4. Установить Wireshark plugin для nRF Sniffer.

### Sniffle (NCC Group)

Open-source firmware для nRF52840:
- https://github.com/nccgroup/Sniffle
- Поддерживает Coded PHY (long range LE).

### Ubertooth One (~$120)

Покрывает BR/EDR + LE.

### ESP32 как sniffer

Слабее, но дешёвый. Esp32-promiscuous-mode позволяет sniffить advertising.

### Ellisys Bluetooth Tracker / Vanguard

Профессиональный, $$$$. Видит всё, дешифрует.

## 3. Android btsnoop

На Android можно включить HCI logging:
- Developer options → Enable Bluetooth HCI snoop log.
- Воспроизведи проблему / использование.
- `adb pull /sdcard/btsnoop_hci.log` (или `/data/log/bt/btsnoop_hci.log`).
- Открой в Wireshark.

Это _золотая_ техника: vendor app часто использует proprietary protocol, видимый только через btsnoop.

## 4. iOS sniffing

Сложнее (PacketLogger в Apple developer tools). Возможно, но требует macOS + iPhone с dev profile.

## 5. Frida basics

```bash
pip install frida-tools
frida-ls-devices
frida-ps -U  # USB android device
```

В project-27 будем hook'ать companion app для перехвата вызовов BT-API.

## 6. Лицензионный аспект

- DMCA exception для security research: с 2016 включает RE BT-устройств в США. Уточни в своей юрисдикции.
- GDPR: если RE-сессия записывает чужие данные — это PII.
- Some BT specs sealed by NDA. Public BT Core spec — открыт. Apple's «Find My» protocol — закрыт.

## Готов?

Идём в [project-24-passive-sniff.md](project-24-passive-sniff.md).

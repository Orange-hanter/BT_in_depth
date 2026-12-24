# Проект 19 — HFP: гарнитура в звонке

## Цель

Подключить BT-гарнитуру в HFP-режиме, понять что происходит при «приём звонка», поработать с AT-командами напрямую через RFCOMM-канал.

## Что вы изучите

- HFP role: Hands-Free (HF, в гарнитуре) vs Audio Gateway (AG, в телефоне).
- HFP service discovery через SDP.
- RFCOMM channel для AT-commands.
- AT-command set (HFP 1.8 standard): `AT+BRSF`, `+CIND`, `+CMER`, `AT+CHLD`, etc.
- Codec negotiation (CVSD vs mSBC): `AT+BAC`, `+BCS`, `AT+BCS`.
- SCO/eSCO link setup после AT-handshake.

## Этапы

### 1. Понять role

При подключении наушников к Linux:
- Linux = AG (Audio Gateway). Имитирует «phone».
- Наушники = HF (Hands-Free).

Можно роли поменять, но это сложнее.

### 2. Подключить и слушать AT

Через ofono / PipeWire HFP по умолчанию работает «само». Чтобы _видеть_ AT-команды:

```bash
sudo btmon -w hfp.snoop &
bluetoothctl connect AA:BB:..
# наушники начнут pairing/обмен AT
# Со phone-side: позвонить кому-то
# Подождать звонка
sudo kill %1
```

В Wireshark: filter `btrfcomm` (сами AT-команды — `bthfp`). Видны строки «AT+...» в payload.

### 3. Эмулировать AG руками

Это сложнее. Шаги:

a) Выключи стандартный HFP backend:

```bash
# В PipeWire — выключить HFP profile
pactl set-card-profile bluez_card.AA_BB_.. off
```

b) Подключись через RFCOMM как сервер с HFP UUID:

Регистрируй сервис в BlueZ через ProfileManager1 с UUID HFP-AG (`0000111F-0000-1000-8000-00805f9b34fb`).

c) В callback'е `NewConnection(device, fd, properties)` — получаешь fd RFCOMM канала.

d) Через fd обменивайся AT.

### 4. AT-handshake (HFP 1.8 канон)

```
HF → AG: AT+BRSF=<features>        # supported features bitmap
AG → HF: +BRSF: <features>
AG → HF: OK
HF → AG: AT+BAC=1,2                # supported codecs: CVSD,mSBC
AG → HF: OK
HF → AG: AT+CIND=?                 # request indicators schema
AG → HF: +CIND: ("service",(0,1)),("call",(0,1)),...
AG → HF: OK
HF → AG: AT+CIND?                  # current values
AG → HF: +CIND: 1,0,0,0,5,0,3
AG → HF: OK
HF → AG: AT+CMER=3,0,0,1           # enable indicator updates
AG → HF: OK
HF → AG: AT+CHLD=?                 # call hold support
AG → HF: +CHLD: ...
AG → HF: OK
HF → AG: AT+BCC                    # Bluetooth Codec Connection request
AG → HF: OK
AG → HF: +BCS: 2                   # use mSBC
HF → AG: AT+BCS=2                  # confirm
AG → HF: OK
# теперь AG может инициировать SCO link
```

Настоящая трасса отличается от канона. `AT+CHLD=?` приходит, только если обе стороны объявили three-way calling в `BRSF`. PipeWire отправляет `+BCS` сразу после `AT+CMER`, не дожидаясь `AT+BCC`. Между командами встречаются вендорные (`AT+XAPL`, `AT+IPHONEACCEV`); на незнакомые AG отвечает `ERROR`, и это не сбой.

### 5. Звонок (call presentation)

При входящем звонке на phone:

```
AG → HF: RING
AG → HF: +CLIP: "+1234567890",129
HF → AG: ATA              # answer
AG → HF: +CIEV: 2,1       # call=1 (active)
# SCO начинается
```

Отбой:
```
HF → AG: AT+CHUP
AG → HF: OK
AG → HF: +CIEV: 2,0
# SCO закрывается
```

### 6. Тестовое окружение

Если нет phone'а для тестов — используй `oFono` с эмулятором телефона `ofono-phonesim` на втором Linux. Сложнее, но воспроизводимо.

Простая альтернатива: подключи наушники, а с Linux side запусти скрипт, который через AT-канал шлёт `+CIEV` и `RING` события как будто звонок.

### 7. Codec switching

CVSD (8 kHz) vs mSBC (16 kHz wideband). `AT+BCS=2` для mSBC.

В `btmon` после AT-handshake посмотри `Enhanced_Setup_Synchronous_Connection` (0x043D; на старых контроллерах — `Setup_Synchronous_Connection`, 0x0428) и `Synchronous_Connection_Complete`. Air mode = `Transparent` для mSBC, `CVSD` для CVSD.

## Критерии успеха

- AT-trace HFP-handshake'а полностью разобран и записан в `hfp-handshake.md`.
- Понимаешь, какой codec действительно выбран и почему.
- Можешь объяснить, что произойдёт при `pactl set-card-profile $card off` посреди звонка.
- Если умеешь Python — твой mini-AG отвечает на основные AT-команды.

## Расширения

- Реализуй mini-HF: Linux как гарнитура, отвечает на phone'е.
- Реализуй HFP Voice Recognition — поддержи `AT+BVRA`.
- Сравни задержку CVSD vs mSBC.

## Ресурсы

- HFP 1.8 spec.
- BlueZ `profiles/audio/hfp-hf.c`, `profiles/audio/telephony.c`, `doc/btmon-hfp.rst`.
- PipeWire `spa/plugins/bluez5/backend-native.c` — встроенный HFP AG/HF.
- oFono: https://git.kernel.org/pub/scm/network/ofono/ofono.git.

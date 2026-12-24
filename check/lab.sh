#!/bin/bash
# Проверяет шаблоны и примеры курса на настоящих ядре и bluetoothd.
# Запуск с хоста: lab/run.sh bash check/lab.sh [ЧАСТЬ...]
# Части: core — шаблоны, модули 02, 04, 06, 08; le — проекты 12, 13, 31, 33; privacy — проект 32.
# Без аргументов — все. Части независимы: их можно запускать одновременно в разных ВМ.
set -u
cd "$(dirname "$0")/.."
. lab/env.sh
T=$(mktemp -d); failed=0
PARTS=" ${*:-core le privacy} "
want() { [[ $PARTS == *" $1 "* ]]; }

ok()   { echo "ok    $1"; }
fail() { echo "FAIL  $1"; sed 's/^/      /' "$2" | tail -15; failed=1; }
# expect ИМЯ ФАЙЛ ШАБЛОН... — в файле должны найтись все шаблоны
expect() {
    local name=$1 file=$2 p; shift 2
    for p; do grep -qE -- "$p" "$file" || { echo "(не найдено: $p)" >>"$file"; fail "$name" "$file"; return; }; done
    ok "$name"
}
# block ФАЙЛ.md ЯЗЫК НОМЕР — достать блок кода из текста
block() { "$PY" - "$@" <<'P'
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
print(re.findall(r"^```%s\n(.*?)^```" % sys.argv[2], text, re.S | re.M)[int(sys.argv[3])])
P
}

if want core; then
# --- C-шаблоны
if make -s -B -C templates CFLAGS="-std=gnu11 -O2 -Wall -Wextra -Wshadow -Werror" >$T/make 2>&1 \
   && gcc -Wall -Wextra -Werror check/l2cap-echo.c -o $T/echo -lbluetooth >>$T/make 2>&1
then ok "C-шаблоны компилируются без предупреждений"; else fail "C-шаблоны" $T/make; fi

timeout 10 templates/hci-raw 0 >$T/raw 2>&1; expect "hci-raw" $T/raw 'Manufacturer: 0x05f1'

# --- GATT: сервер и реклама на hci1, клиент на hci0, слушатель D-Bus рядом
$PY templates/dbus-listener.py >$T/listen 2>&1 & L=$!
$PY templates/gatt-server-skeleton.py hci1 >$T/server 2>&1 & S=$!
$PY templates/advertise.py hci1 >$T/adv 2>&1 & A=$!
sleep 2
timeout 40 $PY templates/gatt-client-skeleton.py "$ADDR1" hci0 >$T/client 2>&1
expect "gatt-client + gatt-server" $T/client '56789abcdef1 \(read,write,notify\)' 'value: 00' 'NOTIFY: 01' 'NOTIFY: 05'
expect "gatt-server: подписка" $T/server 'ReadValue called' '^StartNotify' '^StopNotify'
expect "dbus-listener" $T/listen 'listening for BlueZ' 'Connected = True' '0xffff|65535'
if grep -qE 'Traceback|Error:' $T/adv $T/listen $T/server $T/client; then cat $T/adv $T/listen >$T/tb; fail "Python без исключений" $T/tb; else ok "Python без исключений"; fi

# --- LE CoC
stdbuf -oL templates/le-l2cap-server >$T/coc 2>&1 & C=$!
sleep 1
timeout 20 $T/echo "$ADDR0" "$ADDR1" >$T/echo.log 2>&1; echo "rc=$?" >>$T/echo.log
expect "le-l2cap-server: эхо" $T/echo.log '^rc=0'
kill $L $S $A $C 2>/dev/null

# --- Проект 04: сырые HCI-команды. Реклама своя: после соединения hci1 перестаёт рекламироваться
gcc -Wall -Wextra -Werror check/hci-scan.c -o $T/scan -lbluetooth >$T/scan.log 2>&1
$PY templates/advertise.py hci1 >$T/adv2 2>&1 & A=$!
sleep 2
timeout 20 $T/scan raw 0 >>$T/scan.log 2>&1; echo "raw rc=$?" >>$T/scan.log
expect "проект 04: LE scan через HCI_CHANNEL_RAW" $T/scan.log "^ADV $ADDR1" '^raw rc=0'
timeout 40 $T/scan user 0 "$ADDR1" >$T/user.log 2>&1; echo "user rc=$?" >>$T/user.log
expect "проект 04: scan, connect, disconnect через HCI_CHANNEL_USER" $T/user.log 'resource busy' '^connected: status 0x00' '^user rc=0'
kill $A 2>/dev/null; hciconfig hci0 up; sleep 1

# --- Проект 10: RFCOMM и мост на pty; второе устройство принимает соединения после pairing
gcc -Wall -Wextra -Werror check/rfcomm-pty.c -o $T/rfcomm -lbluetooth -lutil >$T/rf.log 2>&1
forget   # иначе BlueZ помнит hci1 как LE-устройство и ждёт рекламу
timeout 40 $PY lab/pair.py bredr >>$T/rf.log 2>&1
timeout 30 $T/rfcomm "$ADDR0" "$ADDR1" 4 >>$T/rf.log 2>&1; echo "rc=$?" >>$T/rf.log
expect "проект 10: RFCOMM и pty" $T/rf.log '^pty at /dev/pts/' '^reply: HELLO' '^rc=0'

fi

if want le; then
# --- Проект 12: маяки
for kind in ibeacon eddystone; do
    $PY check/beacon.py advertise $kind hci1 >$T/beacon-adv 2>&1 & B=$!
    sleep 1; timeout 20 $PY check/beacon.py scan hci0 3 >$T/$kind 2>&1; kill $B; sleep 0.5
done
expect "проект 12: iBeacon" $T/ibeacon 'major=1 minor=258 power=-59'
expect "проект 12: Eddystone-URL" $T/eddystone "'https://example.com/bt' power=-20"

# --- Проект 13: ATT через L2CAP-сокет, ошибки и длинное значение
gcc -Wall -Wextra -Werror check/att-raw.c -o $T/att -lbluetooth >$T/att.log 2>&1
$PY templates/gatt-server-skeleton.py hci1 >$T/att-srv 2>&1 & S=$!
$PY templates/advertise.py hci1 >$T/adv-att 2>&1 & A=$!
sleep 1.5
timeout 40 $T/att "$ADDR0" "$ADDR1" >>$T/att.log 2>&1
expect "проект 13: сырой ATT, поиск и ошибки" $T/att.log 'uuid 1234.*def1 properties 0x1a' '^read handle 0x0000: error 0x01' \
    '^write to service declaration: error 0x03' '^unknown attribute type: error 0x0a' '^unknown request 0x3e: error 0x06' \
    '^truncated Read Request: error 0x04' '^Read Blob past the end: error 0x07'
expect "проект 13: длинная запись и длинное чтение" $T/att.log '^long value: 4 prepared writes, read back 60 bytes, match'
kill $S $A 2>/dev/null

# --- Проект 33: кэш, Database Hash, Service Changed
modprobe algif_hash; $PY check/db-hash.py test >$T/dbhash 2>&1; expect "проект 33: Database Hash из спецификации" $T/dbhash '^db-hash: ok'
forget
$PY check/gatt-change.py server hci1 >$T/change-srv 2>&1 & S=$!
$PY templates/advertise.py hci1 >$T/adv-change 2>&1 & A=$!
sleep 1.5
timeout 40 $PY lab/pair.py le >$T/change1 2>&1
timeout 30 $PY check/gatt-change.py client "$ADDR1" hci0 >>$T/change1 2>&1
expect "проект 33: таблица до изменения" $T/change1 'bonded: True' '^service e200 value handle 0x.*: 02'
$PY check/db-hash.py "/var/lib/bluetooth/$ADDR0/cache/$ADDR1" >$T/dbhash2 2>&1
expect "проект 33: Database Hash из кэша BlueZ" $T/dbhash2 '^match'
kill -USR1 $S; sleep 1
btmon -w $T/change.snoop >/dev/null 2>&1 & M=$!
sleep 0.5
timeout 30 $PY check/gatt-change.py client "$ADDR1" hci0 >$T/change2 2>&1
kill -INT $M; wait $M; btmon -r $T/change.snoop -i hci0 >>$T/change2 2>&1
expect "проект 33: таблица изменилась без связи" $T/change2 '^service e100 .*: 01' '^service e200 .*: 02' \
    'Handle Value Indication' 'Service Changed \(0x2a05\)'
kill $S $A 2>/dev/null

# --- Проект 31: peripheral просит 100–125 мс, central соглашается; затем поток notifications
forget
D=/sys/kernel/debug/bluetooth/hci1
echo 100 >$D/conn_max_interval; echo 80 >$D/conn_min_interval   # сначала max: ядро требует min <= max
$PY check/gatt-stream.py server hci1 >$T/stream-srv 2>&1 & S=$!
$PY templates/advertise.py hci1 >$T/adv3 2>&1 & A=$!
btmon -w $T/params.snoop >/dev/null 2>&1 & M=$!
sleep 2
timeout 60 $PY check/gatt-stream.py client "$ADDR1" hci0 2000 >$T/stream 2>&1
kill -INT $M; wait $M; kill $S $A 2>/dev/null
expect "проект 31: поток notifications" $T/stream 'received 2000/2000, in order: True'
btmon -r $T/params.snoop -i hci0 >$T/params 2>&1
expect "проект 31: Connection Parameter Update" $T/params 'Connection Parameter Update Request' \
    'Connection Parameters accepted' 'Connection interval: 50.00 msec' 'Connection interval: 100.00 msec'
echo 24 >$D/conn_min_interval; echo 40 >$D/conn_max_interval

fi

if want privacy; then
# --- Проект 32: Just Works даёт шифрование, но не аутентификацию
modprobe algif_skcipher; $PY check/rpa.py test >$T/rpa 2>&1; expect "проект 32: ah() из спецификации" $T/rpa '^rpa: ok'
access() {   # access ИМЯ АРГУМЕНТЫ_КЛИЕНТА... — клиент и трасса рядом
    local out=$1 mon; shift
    btmon -w $T/$out.snoop >/dev/null 2>&1 & mon=$!
    sleep 0.5; timeout 60 $PY check/gatt-access.py client hci0 "$@" >$T/$out 2>&1
    kill -INT $mon; wait $mon; btmon -r $T/$out.snoop -i hci0 >>$T/$out 2>&1
}
forget
$PY check/gatt-access.py server hci1 >$T/access-srv 2>&1 & S=$!
$PY templates/advertise.py hci1 >$T/adv4 2>&1 & A=$!
sleep 1
access justworks NoInputNoOutput
expect "проект 32: Just Works" $T/justworks '^read encrypt-read.*: 02' '^read encrypt-authenticated-read.*error' 'Insufficient Authentication'
kill $S $A 2>/dev/null; forget

# --- Проект 32: Privacy = device, RPA, повторное подключение, потеря ключа
daemon() { pkill -x bluetoothd; sleep 0.5; setsid /usr/libexec/bluetooth/bluetoothd -n "$@" >>/tmp/bluetoothd.log 2>&1 </dev/null & sleep 2; }
sed 's/^#Privacy = off/Privacy = device/' /etc/bluetooth/main.conf >$T/main.conf
daemon -f $T/main.conf
$PY check/gatt-access.py server hci1 >$T/access-srv 2>&1 & S=$!
$PY templates/advertise.py hci1 >$T/adv5 2>&1 & A=$!
sleep 1
access private KeyboardDisplay
expect "проект 32: Numeric Comparison открывает все уровни" $T/private '^found: .* random paired=False' '^read encrypt-read.*: 02' '^read encrypt-authenticated-read.*: 03' '^read secure-read.*: 04'
KEY=$(sed -n '/^\[IdentityResolvingKey\]/,/^$/s/^Key=//p' "/var/lib/bluetooth/$ADDR0/$ADDR1/info")
RPA=$(awk '/^found:/{print $2}' $T/private)
{ echo "key $KEY rpa $RPA"; $PY check/rpa.py resolve "$($PY check/rpa.py bluez "$KEY")" "$RPA"; } >$T/resolve 2>&1
expect "проект 32: RPA разрешён ключом из info" $T/resolve '^resolved'
access again KeyboardDisplay nopair
expect "проект 32: подключение по сохранённому ключу" $T/again "^found: $ADDR1 public paired=True" '^read secure-read.*: 04'
printf 'select %s\nremove %s\n' "$ADDR1" "$ADDR0" | timeout 5 bluetoothctl >/dev/null 2>&1; sleep 1
access lost KeyboardDisplay nopair
expect "проект 32: ключ потерян на peripheral" $T/lost 'PIN or Key Missing' '^end: .* paired=True connected=False'
kill $S $A 2>/dev/null
daemon

fi

if want core; then
# --- uhid: ядро должно увидеть клавиатуру и три нажатия 'a'
# Читатель стартует первым: шаблон начинает печатать через секунду после создания устройства
timeout 10 $PY - >$T/uhid 2>&1 <<'P' &
import glob, struct, time
def find():
    for name in glob.glob("/sys/class/input/event*/device/name"):
        if open(name).read().strip() == "lab-virt-kbd":
            return name
while not (name := find()):
    time.sleep(0.05)
time.sleep(0.2)   # udev создаёт узел в /dev/input
presses = 0
with open("/dev/input/" + name.split("/")[4], "rb", buffering=0) as f:
    while presses < 3:
        _, _, etype, code, value = struct.unpack("llHHi", f.read(24))
        presses += (etype, code, value) == (1, 30, 1)    # EV_KEY, KEY_A, нажатие
print("presses:", presses)
P
U=$!
sleep 0.5; templates/uhid-keyboard; wait $U; expect "uhid-keyboard" $T/uhid 'presses: 3'

# --- btsnoop: число записей парсера и btmon совпадает
for f in samples/*.snoop; do
    a=$($PY templates/btsnoop-parser.py "$f" | grep -cv '^#')
    b=$(btmon -r "$f" 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep -cE '^[<>@=] ')
    [ "$a" = "$b" ] && [ "$a" -gt 0 ] && ok "btsnoop-parser $f ($a)" \
        || { echo "парсер: $a, btmon: $b" >$T/snoop; fail "btsnoop-parser $f" $T/snoop; }
done

# --- Драйвер из проекта 23
mkdir $T/km && block 08-drivers-firmware/project-23-custom-driver.md c 0 >$T/km/fake-bt.c \
    && block 08-drivers-firmware/project-23-custom-driver.md Makefile 0 >$T/km/Makefile
{ make -s -C $T/km && insmod $T/km/fake-bt.ko && sleep 1 && hciconfig -a; rmmod fake_bt; dmesg | tail -20; } >$T/drv 2>&1
expect "драйвер project-23: сборка и загрузка" $T/drv '^hci2:'
fi

# Только сообщения после загрузки Bluetooth: раньше ядро пишет WARNING об уязвимостях процессора
dmesg | sed -n '/Bluetooth: Core ver/,$p' >$T/dmesg
if [ ! -s $T/dmesg ]; then echo "в dmesg нет 'Bluetooth: Core ver'" >$T/oops; fail "ядро без ошибок" $T/oops
elif grep -E -A3 'BUG:|Oops|WARNING:' $T/dmesg >$T/oops; then fail "ядро без ошибок" $T/oops
else ok "ядро без ошибок"; fi

exit $failed

#!/bin/bash
# Внутри ВМ: записывает эталонные трассы в samples/. Запуск: lab/run.sh lab/record.sh [каталог]
set -eu
. lab/env.sh
OUT=${1:-samples}
mkdir -p "$OUT"
export PATH=/opt/venv/bin:$PATH

rec() {   # rec ИМЯ КОМАНДА...
    local name=$1; shift
    btmon -w "$OUT/$name.snoop" >/dev/null 2>&1 & local mon=$!
    sleep 1
    echo "== $name"; timeout 40 "$@" || { kill $mon; echo "$name: сценарий не прошёл" >&2; exit 1; }
    sleep 1; kill -INT $mon; wait $mon || true
}
forget() {
    bluetoothctl select "$ADDR0" >/dev/null 2>&1 || true
    printf 'select %s\nremove %s\nselect %s\nremove %s\n' "$ADDR0" "$ADDR1" "$ADDR1" "$ADDR0" \
        | timeout 5 bluetoothctl >/dev/null 2>&1 || true
    sleep 1
}

# hciconfig, а не btmgmt: btmgmt без терминала зависает
rec init bash -c 'hciconfig hci0 down; sleep 1; hciconfig hci0 up; sleep 1'

python3 templates/gatt-server-skeleton.py hci1 >/dev/null & srv=$!
python3 templates/advertise.py hci1 >/dev/null & adv=$!
sleep 2
rec le-gatt python3 templates/gatt-client-skeleton.py "$ADDR1" hci0
forget
rec le-pair python3 lab/pair.py le
forget
make -s -C templates le-l2cap-server
templates/le-l2cap-server & coc=$!
sleep 1
rec le-coc l2test -s -i hci0 -P 0x83 -V le_public -N 3 -b 600 "$ADDR1"
kill $coc $srv $adv
forget
rec bredr-pair python3 lab/pair.py bredr
command ls -l "$OUT"

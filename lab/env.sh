# source lab/env.sh — общие переменные сценариев.
# Номера hciN и адреса btvirt раздаёт в порядке открытия /dev/vhci, поэтому читаем их.
addr() { hciconfig "$1" | awk '/BD Address/{print $3}'; }
ADDR0=$(addr hci0); ADDR1=$(addr hci1)
PY=/opt/venv/bin/python3
export PYTHONUNBUFFERED=1
# Забыть pairing и кэш устройств с обеих сторон
forget() {
    bluetoothctl select "$ADDR0" >/dev/null 2>&1 || true
    printf 'select %s\nremove %s\nselect %s\nremove %s\n' "$ADDR0" "$ADDR1" "$ADDR1" "$ADDR0" \
        | timeout 5 bluetoothctl >/dev/null 2>&1 || true
    sleep 1
}

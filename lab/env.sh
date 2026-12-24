# source lab/env.sh — общие переменные сценариев.
# Номера hciN и адреса btvirt раздаёт в порядке открытия /dev/vhci, поэтому читаем их.
addr() { hciconfig "$1" | awk '/BD Address/{print $3}'; }
ADDR0=$(addr hci0); ADDR1=$(addr hci1)
PY=/opt/venv/bin/python3
export PYTHONUNBUFFERED=1

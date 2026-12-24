#!/bin/bash
# Запускает стенд: контейнер, в нём виртуальная машина с двумя виртуальными адаптерами.
#   lab/run.sh              — интерактивная оболочка внутри стенда
#   lab/run.sh КОМАНДА ...  — выполнить команду внутри стенда и выйти
# Нужен Linux с Docker. Без /dev/kvm работает, но загрузка занимает минуты.
set -eu
cd "$(dirname "$0")/.."
IMAGE=bt-in-depth-lab
docker build -q -t "$IMAGE" lab >/dev/null

args=(--rm -v "$PWD":/course -e LAB_TIMEOUT="${LAB_TIMEOUT:-0}")
[ -e /dev/kvm ] && args+=(--device /dev/kvm)
[ -t 0 ] && [ $# -eq 0 ] && args+=(-it)
exec docker run "${args[@]}" "$IMAGE" /course/lab/boot.sh "$@"

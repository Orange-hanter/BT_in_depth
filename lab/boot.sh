#!/bin/bash
# Внутри контейнера: загружает ВМ. Код возврата команды передаётся через файл,
# потому что vng не всегда возвращает его сам.
set -eu
# --rw: ВМ пишет в файловую систему контейнера, она удаляется после выхода
vm=(vng -r "$(echo /boot/vmlinuz-*)" --memory 1G --cpus 2 --rw --user root)
if [ $# -eq 0 ]; then
    exec "${vm[@]}" -- "/course/lab/up.sh && cd /course && bash -i"
fi
printf '%q ' "$@" > /tmp/lab-cmd
echo 125 > /tmp/lab-rc
timeout "${LAB_TIMEOUT:-0}" "${vm[@]}" -- \
    "/course/lab/up.sh && cd /course && bash /tmp/lab-cmd; echo \$? > /tmp/lab-rc" </dev/null || true
# Файлы, созданные в курсе от root, отдаём владельцу каталога
find /course -path /course/.git -prune -o -user root -exec chown -h --reference=/course {} +
exit "$(cat /tmp/lab-rc)"

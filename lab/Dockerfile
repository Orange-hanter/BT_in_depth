# Виртуальный стенд: QEMU + ядро Debian + bluetoothd + btvirt.
# Реальный адаптер и bluetoothd хоста не затрагиваются.
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
        linux-image-amd64 kmod qemu-system-x86 virtme-ng busybox-static \
        bluez bluez-test-tools dbus \
        gcc make libc6-dev libbluetooth-dev python3 python3-venv \
        tshark procps iproute2 udev \
    && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir 'dbus-fast==5.2.0' 'bleak==3.1.0'
# Заголовки ядра: собрать модуль из проекта 23 и загрузить его внутри ВМ
RUN apt-get update && apt-get install -y --no-install-recommends linux-headers-amd64 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /course

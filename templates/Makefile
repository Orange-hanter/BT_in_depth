## BT templates Makefile.

CC      ?= cc
CFLAGS  ?= -std=gnu11 -O2 -g -Wall -Wextra -Wshadow -fno-omit-frame-pointer
LDFLAGS ?=
LIBS    := -lbluetooth

SRCS := hci-raw.c le-l2cap-server.c uhid-keyboard.c
BINS := $(SRCS:.c=)

.PHONY: all clean

all: $(BINS)

%: %.c
	$(CC) $(CFLAGS) -o $@ $< $(LIBS)

clean:
	rm -f $(BINS) *.o

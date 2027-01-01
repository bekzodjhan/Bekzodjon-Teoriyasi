# BZT-2L native kernel. The Python module bztx.twolayer stays the reference;
# this build must stay byte-identical to it (bztx/tests/test_bztx.py enforces that).
CC     ?= cc
CFLAGS ?= -O3 -march=native -ffp-contract=off -fno-fast-math -Wall -Wextra

all: libbzt2l.so bzt2l

libbzt2l.so: bzt2l.c
	$(CC) $(CFLAGS) -shared -fPIC -o $@ $< -lm

bzt2l: bzt2l.c
	$(CC) $(CFLAGS) -DBZT2L_MAIN -o $@ $< -lm

bench: bzt2l
	./bzt2l 1000000 14 1024

clean:
	rm -f libbzt2l.so bzt2l

.PHONY: all bench clean

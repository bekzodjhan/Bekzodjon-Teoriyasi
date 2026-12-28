CC      ?= gcc
CFLAGS  ?= -O2 -std=c11 -Wall -Wextra -fno-fast-math -ffp-contract=off
LDLIBS  ?= -lm
BUILD   := build

all: $(BUILD)/exhaustive $(BUILD)/selftest $(BUILD)/bench

$(BUILD):
	mkdir -p $(BUILD)

$(BUILD)/%: %.c bzt.c bzt.h | $(BUILD)
	$(CC) $(CFLAGS) -o $@ $< bzt.c $(LDLIBS)

check: all
	@echo '== encoder vectors vs the Python implementation =='
	@python3 gen_vectors.py | $(BUILD)/selftest
	@echo '== exhaustive decode over all 2^32 codes (writes results/exhaustive.csv) =='
	@$(BUILD)/exhaustive > ../results/exhaustive.csv

bench: $(BUILD)/bench
	@$(BUILD)/bench --csv > ../results/speed_native.csv

bench-text: $(BUILD)/bench
	@$(BUILD)/bench

clean:
	rm -rf $(BUILD)

.PHONY: all check bench bench-text clean

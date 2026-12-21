CXX ?= g++
ARCH ?= native
CXXFLAGS ?= -O3 -march=$(ARCH) -std=c++17 -fopenmp -Wall -Wextra
N ?= 10000000
REPS ?= 5

.PHONY: all test check bench local clean
# VM da SIGILL bo'lsa: make ARCH=x86-64-v2

all: build/bzt_hpc

build/bzt_hpc: bzt_hpc.cpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) $< -o $@

test: build/bzt_hpc
	python3 bzt_reference.py

check: build/bzt_hpc
	mkdir -p results/dump
	./build/bzt_hpc --n 1000 --reps 1 --dataset uniform --threads 1 --dump-dir results/dump
	python3 bzt_reference.py --check-dump results/dump

bench: build/bzt_hpc
	./build/bzt_hpc --n $(N) --reps $(REPS) --dataset uniform

local: build/bzt_hpc
	./run_local.sh $(N) $(REPS)

clean:
	rm -rf build results/*.csv results/summary.md

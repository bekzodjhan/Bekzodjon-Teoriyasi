#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
CXX="${CXX:-g++}"
"$CXX" -O3 -std=c++17 -fopenmp src/bzt_hpc.cpp -o bzt_hpc
./bzt_hpc "${1:-10000000}" "${2:-5}"
python3 src/bzt_reference.py

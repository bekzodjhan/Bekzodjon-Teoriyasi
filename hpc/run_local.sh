#!/usr/bin/env bash
# Local reproduction: build, verify byte-exactness, benchmark, aggregate.
# Usage: ./run_local.sh [N] [REPS]
set -euo pipefail
cd "$(dirname "$0")"

CXX="${CXX:-g++}"
FLAGS="${FLAGS:--O3 -march=native -std=c++17 -fopenmp -Wall -Wextra}"
N="${1:-10000000}"
REPS="${2:-5}"
JOBS="$(nproc)"

mkdir -p build results results/dump
"$CXX" $FLAGS bzt_hpc.cpp -o build/bzt_hpc

echo "== reference tests =="
python3 bzt_reference.py

echo "== cross-language byte-exactness =="
./build/bzt_hpc --n 1000 --reps 1 --dataset uniform --threads 1 \
  --dump-dir results/dump > /dev/null
python3 bzt_reference.py --check-dump results/dump

echo "== benchmark: N=$N reps=$REPS threads=1,$JOBS =="
for ds in uniform sequential clustered lowcard sparse; do
  for th in 1 "$JOBS"; do
    ./build/bzt_hpc --n "$N" --reps "$REPS" --dataset "$ds" --threads "$th" \
      --csv "results/${ds}_t${th}_n${N}.csv" > /dev/null
    echo "  done $ds threads=$th"
  done
done

python3 analyze.py results/*.csv --out results/summary.md
echo "== wrote results/summary.md =="

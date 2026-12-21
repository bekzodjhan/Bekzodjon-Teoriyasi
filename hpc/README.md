# BZT-30 HPC benchmark (audited)

Runnable, race-free, byte-exact implementation of the BZT-30 packing
demonstrator plus a fair baseline matrix and an HPC-ready experiment.

## Byte format (normative)

`value j` occupies bits `[30*j, 30*j+30)` of the stream. Bit `b` is bit
`b % 8` of byte `b / 8` — **LSB-first inside every byte** (little-endian
bit order). `bzt_reference.py` is the normative implementation; the C++
binary must reproduce its bytes exactly (`make check`).

Domain: `N in [10_000_000_000, 10_999_999_999]`, offset `k = N - BASE`,
`0 <= k < 2^30`.

## Build

```bash
make            # g++ -O3 -march=native -std=c++17 -fopenmp
make test       # Python reference property tests
make check      # C++ vs Python byte-exact cross-check
```

## Run

```bash
./build/bzt_hpc --n 10000000 --reps 5 --dataset uniform --threads 4
./build/bzt_hpc --n 10000000 --reps 5 --dataset sequential --csv out.csv
./run_local.sh 10000000 5      # all datasets + analysis
```

Datasets: `uniform`, `sequential`, `clustered`, `lowcard`, `sparse`.

Methods: `uint32_memcpy` (lower bound), `uint32_scalar` (compiler may
auto-vectorise this), `bzt30_scalar`, `bzt30_omp`, `delta_varint`
(strong baseline for structured data).

## HPC

```bash
sbatch --partition=<name> --account=<acct> run_slurm.sh   # 15 array tasks
python3 analyze.py results/*.csv --out results/summary.md
```

## What was fixed vs the original package

1. **Data race in `pack30`.** The original grouped 4 values (120 bit =
   15 byte) but the 4th value wrote 5 bytes from byte 11 → byte 15, which
   is the next group's first byte. `out[dst] |= ...` is a non-atomic
   read-modify-write. `expert/race_demo.cpp` reproduces the out-of-group
   write deterministically. Groups are now 8 values (240 bit = 30 byte)
   and every value writes only the bytes it owns.
2. **Baseline.** The original "encode" was a `std::vector` copy. Now there
   is a `memcpy` lower bound and a byte-write variant, so the comparison
   is explicit.
3. **Accounting.** Payload and payload+header (32 B) are both reported;
   peak RSS is recorded.
4. **Strong baseline.** `delta_varint` is included because it beats
   BZT-30 by up to 4x on sequential/sparse data — a fair comparison needs it.
5. **Cross-language check.** `--dump-dir` + `bzt_reference.py --check-dump`
   proves the C++ and Python bytes are identical.

## Boshqa mashinada qurilgan binary

`build/bzt_hpc` ni ko'chirib yubormang: `-march=native` binary boshqa CPU da
`SIGILL` (Illegal instruction) beradi. Har yangi mashinada:

```bash
make clean && make          # yoki VM uchun: make ARCH=x86-64-v2
```

## Honest limits

- Payload-only microbenchmark; no file system, index or random-access cost.
- OpenMP scaling is memory-bandwidth-bound (~1.15x at 4 threads, 50M values).
- `uint32_scalar` is auto-vectorised by GCC; do not read it as a scalar cost.
- Results are machine-specific; record CPU model, compiler and flags.

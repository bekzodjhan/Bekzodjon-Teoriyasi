#!/usr/bin/env python3
"""Fair native benchmark driver: builds csrc (if needed), runs bench2 and stores the CSV.

Protocol (also stated in results/README.md):
  * one compiler, one flag set (`-O2`, no `-march=native`), one machine, one process;
  * identical input arrays for every format (splitmix64, fixed seed);
  * a warm-up pass over every kernel before any timing;
  * `reps` repetitions per kernel, median of the per-repetition ns/op;
  * every kernel folds its result into a checksum so nothing is optimised away;
  * accuracy is measured by the same kernels on the same arrays, next to the speed.

    python3 benchmarks/native_bench.py                 # n=2^20, reps=7
    python3 benchmarks/native_bench.py --n 262144 --reps 5
"""
import argparse
import csv
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
CSRC = ROOT / "csrc"
EXE = CSRC / "build" / "bench2"


def build() -> None:
    EXE.parent.mkdir(exist_ok=True)
    sources = ["bench2.c", "bzt.c", "bzt_fast.c"]
    subprocess.run(["gcc", "-O2", "-std=c11", "-o", str(EXE), *sources, "-lm"],
                   cwd=CSRC, check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1 << 20)
    ap.add_argument("--reps", type=int, default=7)
    ap.add_argument("--out", default=str(ROOT / "results" / "speed_fair.csv"))
    args = ap.parse_args()
    if not EXE.exists() or any((CSRC / s).stat().st_mtime > EXE.stat().st_mtime
                              for s in ("bench2.c", "bzt.c", "bzt_fast.c", "bzt_fast.h")):
        build()
    rows = list(csv.DictReader(
        subprocess.run([str(EXE), "--n", str(args.n), "--reps", str(args.reps), "--csv"],
                       capture_output=True, text=True, check=True).stdout.splitlines()))
    with open(args.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["format", "op", "ns_per_op", "max_abs_error", "note"])
        w.writeheader()
        w.writerows(rows)
    print(f"{'format':18s} {'op':8s} {'ns/op':>9s} {'max|err|':>12s}")
    for r in rows:
        print(f"{r['format']:18s} {r['op']:8s} {float(r['ns_per_op']):9.3f} "
              f"{float(r['max_abs_error']):12.3e}")
    print(f"\nwrote {args.out}  (n={args.n}, reps={args.reps})")


if __name__ == "__main__":
    main()

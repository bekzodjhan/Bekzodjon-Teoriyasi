#!/usr/bin/env python3
"""Speed benchmark.

Two layers, reported separately and never mixed into one number:

* `python` rows — the exact `Fraction` reference path. This measures the *prototype*, not
  the format: `Fraction` arithmetic dominates. It is reported because the project asked for
  encode/decode timings, and it must not be compared with hardware binary32.
* `native` rows — the C implementation in `csrc/` (built by `make -C csrc`), same machine,
  same data. Only these rows may be compared across formats.

    python3 benchmarks/speed.py --quick
    python3 benchmarks/speed.py            # writes results/speed.csv, results/speed_native.csv
"""
from __future__ import annotations

import argparse
import csv
import os
import pathlib
import platform
import subprocess
import sys
import time
from fractions import Fraction

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from bzt_ce32 import FORMATS, ExactAccum, correctly_rounded          # noqa: E402
from bzt_ce32.a21 import A21, A21_FIX                               # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "results"
CSRC = HERE.parent / "csrc"


def make_values(n: int, seed: int = 3):
    rng = np.random.default_rng(seed)
    vals = (rng.standard_normal(n) * 10.0 ** rng.integers(-3, 4, n)).astype(np.float64)
    return [float(v) for v in vals]


def timeit(fn, arg_list, repeat: int = 3) -> float:
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn(arg_list)
        best = min(best, time.perf_counter() - t0)
    return best * 1e9 / len(arg_list)          # ns per operation


def python_rows(n: int):
    vals = make_values(n)
    fracs = [Fraction(v) for v in vals]
    rows = []
    for name in ("p24", "a21", "a21_fix", "a22", "a23", "q16.16", "posit32_es2"):
        fmt = FORMATS[name]
        codes = [fmt.encode_frac(v) for v in fracs]
        t_enc = timeit(lambda xs: [fmt.encode_frac(v) for v in xs], fracs)
        t_dec = timeit(lambda cs: [fmt.decode_frac(c) for c in cs], codes)
        t_rt = timeit(lambda xs: [fmt.decode_frac(fmt.encode_frac(v)) for v in xs], fracs)
        rows.append({"impl": "python", "format": name, "op": "encode", "ns_per_op": t_enc,
                     "n": n, "note": "exact Fraction prototype"})
        rows.append({"impl": "python", "format": name, "op": "decode", "ns_per_op": t_dec,
                     "n": n, "note": "exact Fraction prototype"})
        rows.append({"impl": "python", "format": name, "op": "encode+decode", "ns_per_op": t_rt,
                     "n": n, "note": "exact Fraction prototype"})
    a = A21.encode_frac("1.5"), A21.encode_frac("2.25")
    t_add = timeit(lambda _: [correctly_rounded(A21, "add", a[0], a[1]) for _ in range(2000)],
                   list(range(2000)))
    t_mul = timeit(lambda _: [correctly_rounded(A21, "mul", a[0], a[1]) for _ in range(2000)],
                   list(range(2000)))
    rows.append({"impl": "python", "format": "a21", "op": "add(exact)", "ns_per_op": t_add,
                 "n": 2000, "note": "exact rational + one rounding"})
    rows.append({"impl": "python", "format": "a21", "op": "mul(exact)", "ns_per_op": t_mul,
                 "n": 2000, "note": "exact rational + one rounding"})
    acc = ExactAccum()
    t_kul = timeit(lambda xs: [acc.add_product(x, x) for x in xs], vals[:2000])
    rows.append({"impl": "python", "format": "p24", "op": "exact_accum_add_product",
                 "ns_per_op": t_kul, "n": 2000, "note": "wide-integer accumulator"})
    t_np = timeit(lambda xs: np.asarray(xs, dtype=np.float32), vals)
    rows.append({"impl": "python+numpy", "format": "p24", "op": "encode(vectorised)",
                 "ns_per_op": t_np, "n": len(vals), "note": "hardware cast, reference floor"})
    return rows


def native_rows():
    """Run the C benchmark if it has been built."""
    exe = CSRC / "build" / "bench"
    if not exe.exists():
        return [], "C benchmark not built (run `make -C csrc`)"
    out = subprocess.run([str(exe), "--csv"], capture_output=True, text=True, check=True)
    rows = []
    for line in out.stdout.strip().splitlines():
        if line.startswith("format,") or not line:
            continue
        parts = line.split(",")
        rows.append({"impl": "native", "format": parts[0], "op": parts[1],
                     "ns_per_op": float(parts[2]), "n": int(parts[3]), "note": parts[4]})
    return rows, "C -O3, gcc"


def environment() -> str:
    lines = [f"date: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}",
             f"python: {platform.python_version()} ({platform.python_implementation()})",
             f"numpy: {np.__version__}",
             f"os: {platform.platform()}",
             f"machine: {platform.machine()}",
             f"processor: {platform.processor() or 'unknown'}",
             f"cpu_count: {os.cpu_count()}"]
    try:
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                if line.lower().startswith("model name"):
                    lines.append(f"cpu: {line.split(':', 1)[1].strip()}")
                    break
    except OSError:
        pass
    try:
        gcc = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout
        lines.append(f"gcc: {gcc.splitlines()[0]}")
    except (OSError, IndexError):
        lines.append("gcc: missing")
    lines.append(f"uname: {subprocess.run(['uname', '-a'], capture_output=True, text=True).stdout.strip()}")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    n = 2000 if args.quick else 20000
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "environment.txt").write_text(environment())
    rows = python_rows(n)
    with open(OUT / "speed.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["impl", "format", "op", "ns_per_op", "n", "note"])
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['impl']:12s} {r['format']:12s} {r['op']:26s} {r['ns_per_op']:10.1f} ns")
    nat, why = native_rows()
    if nat:
        with open(OUT / "speed_native.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["impl", "format", "op", "ns_per_op", "n", "note"])
            w.writeheader()
            w.writerows(nat)
        print(f"\nnative rows: {len(nat)} -> results/speed_native.csv")
        for r in nat:
            print(f"{r['format']:16s} {r['op']:26s} {r['ns_per_op']:8.3f} ns")
    else:
        print(f"\n{why}")
    print("\nenvironment written to results/environment.txt")


if __name__ == "__main__":
    main()

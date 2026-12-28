#!/usr/bin/env python3
"""ML workloads: where a 32-bit storage format helps and where it does not.

Two modes per format, because they answer different questions:

* `storage`   — quantise the inputs once, compute in binary64, quantise the output.
                This is what a "drop-in 4-byte weight format" actually buys.
* `arithmetic`— quantise after every arithmetic step (what a format-native kernel would do).

Reference is always binary64, and the *same* values feed every format.

    python3 benchmarks/ml_workloads.py --quick
    python3 benchmarks/ml_workloads.py          # writes results/ml.csv
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from bzt_ce32 import FORMATS                                     # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
FMTS = ["p24", "a21", "a21_fix", "a22", "a23", "posit32_es2", "q16.16"]


def q(name: str, x):
    """Quantise an array (or a scalar) with the format's vectorised quantiser."""
    return FORMATS[name].quantize(np.asarray(x, dtype=np.float64))


def q1(name: str, v: float) -> float:
    return float(np.ravel(q(name, np.array([float(v)])))[0])


def rel_err(got: np.ndarray, ref: np.ndarray) -> float:
    denom = np.maximum(np.abs(ref), 1e-300)
    return float(np.max(np.abs(got - ref) / denom))


def dot(n: int, rng):
    a = rng.standard_normal(n) * 0.02
    b = rng.standard_normal(n)
    ref = float(np.dot(a, b))
    out = {}
    for name in FMTS:
        qa, qb = q(name, a), q(name, b)
        # storage mode: quantised operands, binary64 accumulation
        storage = float(np.dot(qa, qb))
        # arithmetic mode: quantise after each multiply and each addition
        acc = 0.0
        for x, y in zip(qa, qb):
            acc = q1(name, acc + q1(name, float(x) * float(y)))
        out[name] = (rel_err(np.array([storage]), np.array([ref])),
                     rel_err(np.array([acc]), np.array([ref])))
    f32 = float(np.dot(a.astype(np.float32), b.astype(np.float32)))
    out["float32"] = (rel_err(np.array([f32]), np.array([ref])),)
    return out


def matmul(n: int, rng):
    A = rng.standard_normal((n, n)) * 0.1
    B = rng.standard_normal((n, n)) * 0.1
    ref = A @ B
    out = {}
    for name in FMTS:
        qa, qb = q(name, A), q(name, B)
        storage = qa @ qb
        k = min(n, 16)                       # format-native loop on a sub-block
        acc = np.zeros((k, k))
        for i in range(k):
            for j in range(k):
                s = 0.0
                for t in range(n):
                    s = q1(name, s + q1(name, float(qa[i, t]) * float(qb[t, j])))
                acc[i, j] = s
        out[name] = (rel_err(storage, ref), rel_err(acc, ref[:k, :k]))
    out["float32"] = (rel_err(A.astype(np.float32) @ B.astype(np.float32), ref),)
    return out


def softmax(rows: int, n: int, rng):
    z = rng.standard_normal((rows, n)) * 4.0
    e = np.exp(z - z.max(axis=1, keepdims=True))
    ref = e / e.sum(axis=1, keepdims=True)
    out = {}
    for name in FMTS:
        qz = q(name, z)
        e = np.exp(qz - qz.max(axis=1, keepdims=True))
        p = e / e.sum(axis=1, keepdims=True)         # normalisation in binary64
        os_ = rel_err(p, ref)
        # heavy variant: probabilities themselves stored in the format
        pn = q(name, p)
        pn = pn / pn.sum(axis=1, keepdims=True)
        out[name] = (os_, rel_err(pn, ref))
    return out


def mlp(rows: int, rng):
    x = rng.standard_normal((rows, 32))
    w1 = rng.standard_normal((32, 64)) * 0.2
    b1 = rng.standard_normal(64) * 0.05
    w2 = rng.standard_normal((64, 10)) * 0.2
    b2 = rng.standard_normal(10) * 0.05
    h = np.tanh(x @ w1 + b1)
    ref = h @ w2 + b2
    out = {}
    for name in FMTS:
        qx, qw1, qb1, qw2, qb2 = (q(name, v) for v in (x, w1, b1, w2, b2))
        h = np.tanh(qx @ qw1 + qb1)
        storage = h @ qw2 + qb2
        hq = q(name, h)
        hq = q(name, np.tanh(q(name, qx @ qw1 + qb1)))
        arith = q(name, hq @ qw2 + qb2)
        out[name] = (rel_err(storage, ref), rel_err(arith, ref))
    return out


def grad_accum(n: int, rng):
    """Sum of many small, partially cancelling gradients."""
    g = rng.standard_normal(n) * 1e-3
    g[1::2] = -g[1::2] * 0.999               # near-cancellation
    ref = float(np.sum(g))
    out = {}
    for name in FMTS:
        qg = q(name, g)
        storage = float(np.sum(qg))
        acc = 0.0
        for v in qg:
            acc = q1(name, acc + float(v))
        out[name] = (rel_err(np.array([storage]), np.array([ref])),
                     rel_err(np.array([acc]), np.array([ref])))
    f32 = float(np.sum(g.astype(np.float32)))
    out["float32"] = (rel_err(np.array([f32]), np.array([ref])),)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    rng = np.random.default_rng(2026)
    n_dot = 512 if args.quick else 4096
    n_mm = 32 if args.quick else 64
    rows = []
    for wl, res in (("dot", dot(n_dot, rng)),
                    ("matmul", matmul(n_mm, rng)),
                    ("softmax", softmax(64, 512, rng)),
                    ("mlp_forward", mlp(512, rng)),
                    ("grad_accum", grad_accum(2048 if args.quick else 20000, rng))):
        for name, vals in res.items():
            row = {"workload": wl, "format": name, "storage_max_rel": vals[0]}
            row["arithmetic_max_rel"] = vals[1] if len(vals) > 1 else ""
            rows.append(row)
            print(f"{wl:14s} {name:12s} storage={vals[0]:.3e}"
                  f"{'' if len(vals) < 2 else f'  arithmetic={vals[1]:.3e}'}")
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "ml.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["workload", "format", "storage_max_rel",
                                           "arithmetic_max_rel"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nwrote {OUT / 'ml.csv'}")


if __name__ == "__main__":
    main()

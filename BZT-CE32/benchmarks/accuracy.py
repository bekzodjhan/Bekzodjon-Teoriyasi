#!/usr/bin/env python3
"""Accuracy benchmark — exact reference, no binary64 oracle.

Every input is generated as an exact rational (`Fraction`) from decimal digits, encoded from
that rational and decoded back to an exact rational; errors are exact differences that are
converted to binary64 only when written to CSV.

    python3 benchmarks/accuracy.py --quick     # fast pass, ~2k values per dataset
    python3 benchmarks/accuracy.py             # full pass, ~10k values per dataset

Writes results/accuracy.csv and results/accuracy_bins.csv.
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import random
import sys
from decimal import Decimal
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from bzt_ce32 import FORMATS
from bzt_ce32.a21 import A21, A22, A23
from bzt_ce32.reference import rel, summarise

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "results"


def F(x) -> Fraction:
    return Fraction(x)


def ds_uniform(lo: int, hi: int, n: int, rng: random.Random):
    """Uniform in [lo, hi) with 10^-9 resolution, exact."""
    out = []
    span = hi - lo
    for _ in range(n):
        num = rng.randrange(lo * 10 ** 9, (lo + span) * 10 ** 9)
        out.append(Fraction(num, 10 ** 9))
    return out


def ds_log_uniform(lo_exp: int, hi_exp: int, n: int, rng: random.Random):
    out = []
    for _ in range(n):
        e = rng.randrange(lo_exp, hi_exp + 1)
        mant = rng.randrange(1, 10 ** 6) / 10 ** 6
        sign = rng.choice([1, -1])
        val = Decimal(mant) * (Decimal(10) ** e)
        out.append(sign * Fraction(val))
    return out


def ds_near_integer(n_max: int, n: int, rng: random.Random):
    gaps = ["0.0000001", "0.00001", "0.001", "0.1", "0.3", "0.49"]
    out = []
    for _ in range(n):
        base = rng.randrange(1, n_max + 1)
        gap = Fraction(Decimal(rng.choice(gaps)))
        out.append(rng.choice([1, -1]) * (base + gap))
    return out


def ds_near_zero(n: int, rng: random.Random):
    out = []
    for _ in range(n):
        e = rng.randrange(1, 16)
        mant = rng.randrange(1, 10 ** 6)
        out.append(rng.choice([1, -1]) * Fraction(mant, 10 ** (6 + e)))
    return out


def ds_boundaries():
    texts = ["0.99", "0.999", "0.999999", "1.000001", "1.0000001", "-0.999999",
             "12.999999", "99.9999999", "-12.999999", "0.5", "-0.5", "1", "-1", "2", "-2",
             "127.999999", "128", "-128", "0.0000001", "-0.0000001", "1e-7", "-1e-7"]
    out = [Fraction(Decimal(t)) for t in texts]
    for fmt in (A21, A22, A23):
        out += [fmt.min_normal(), fmt.min_subnormal(), fmt.max_finite(),
                -fmt.min_normal(), -fmt.min_subnormal(), -fmt.max_finite(),
                Fraction(fmt.zone) - Fraction(1, 2 ** fmt.F), Fraction(fmt.zone) - Fraction(1, 2 ** 60)]
    return out


def ds_ml(n: int, rng: random.Random):
    """Weights as they occur in practice: exact binary64 values from a normal generator."""
    import numpy as np
    r = np.random.default_rng(7)
    small = r.standard_normal(n // 2) * 0.02
    wide = r.standard_normal(n - n // 2)
    return [Fraction(float(v)) for v in np.concatenate([small, wide])]


def ds_adversarial(n: int, rng: random.Random):
    """Quantization-cell boundaries of A21 and of binary32."""
    out = []
    for _ in range(n):
        base = rng.randrange(1, 128)
        kind = rng.randrange(4)
        if kind == 0:
            out.append(Fraction(base) + Fraction(rng.randrange(0, 2 ** 22), 2 ** 22))
        elif kind == 1:
            out.append(Fraction(base) + Fraction(2 * rng.randrange(0, 2 ** 21) + 1, 2 ** 23))
        elif kind == 2:
            out.append(-(Fraction(base) + Fraction(rng.randrange(0, 2 ** 22), 2 ** 22)))
        else:
            e = rng.randrange(-20, 20)
            out.append(Fraction(base) * Fraction(2) ** e)
    return out


def datasets(scale: int, seed: int = 20261228):
    rng = random.Random(seed)
    n = scale
    return {
        "uniform[-1,1]": ds_uniform(-1, 1, n, rng),
        "uniform[-100,100]": ds_uniform(-100, 100, n, rng),
        "uniform[0,1]": ds_uniform(0, 1, n, rng),
        "log-uniform 1e-12..1e12": ds_log_uniform(-12, 12, n, rng),
        "near-integer": ds_near_integer(127, n, rng),
        "near-zero": ds_near_zero(n, rng),
        "boundaries": ds_boundaries(),
        "adversarial": ds_adversarial(n, rng),
        "ml-like": ds_ml(n, rng),
    }


def run_format(name: str, values: list[Fraction]) -> dict:
    fmt = FORMATS[name]
    abs_errs, rel_errs = [], []
    overflow = underflow = 0
    for x in values:
        c = fmt.encode_frac(x)
        v = fmt.decode_frac(c)
        if isinstance(v, float):
            if v != v or v in (float("inf"), float("-inf")):    # inf / nan
                overflow += 1
                abs_errs.append(abs(x))
                rel_errs.append(Fraction(1))
                continue
            v = Fraction(v)
        if v == 0 and x != 0:
            underflow += 1
        abs_errs.append(abs(v - x))
        rel_errs.append(rel(x, v))
    row = summarise(abs_errs, rel_errs)
    row.update({"format": name, "overflow_or_nonfinite": overflow, "underflow_to_zero": underflow})
    return row


def bins(name: str, values: list[Fraction]) -> list[dict]:
    """Max/mean relative error per decade of magnitude (the error heat table)."""
    fmt = FORMATS[name]
    buckets: dict[int, list] = {}
    for x in values:
        if x == 0:
            continue
        e = abs(x).numerator.bit_length() - abs(x).denominator.bit_length()
        buckets.setdefault(e, []).append(x)
    rows = []
    for e in sorted(buckets):
        errs, rels = [], []
        for x in buckets[e]:
            v = fmt.decode_frac(fmt.encode_frac(x))
            if not isinstance(v, Fraction):
                if v != v or v in (float("inf"), float("-inf")):
                    continue
                v = Fraction(v)
            errs.append(abs(v - x))
            r = rel(x, v)
            if r is not None:
                rels.append(r)
        if not errs:
            continue
        rows.append({
            "format": name, "binade": e, "n": len(errs),
            "max_abs": float(max(errs)), "mean_abs": float(sum(errs) / len(errs)),
            "max_rel": float(max(rels)) if rels else float("nan"),
            "mean_rel": float(sum(rels) / len(rels)) if rels else float("nan"),
        })
    return rows


FIELDS = ["format", "dataset", "n", "max_abs", "mean_abs", "median_abs", "max_rel",
          "mean_rel", "median_rel", "p90_rel", "p99_rel", "p999_rel", "exact_hits",
          "overflow_or_nonfinite", "underflow_to_zero"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--formats", default="p24,a21,a21_fix,a22,a23,q16.16,posit32_es2")
    ap.add_argument("--out", default=str(OUT / "accuracy.csv"))
    args = ap.parse_args()
    scale = 400 if args.quick else 2000
    data = datasets(scale)
    names = args.formats.split(",")
    OUT.mkdir(parents=True, exist_ok=True)
    rows, bin_rows = [], []
    with open(args.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for dname, values in data.items():
            for fname in names:
                row = run_format(fname, values)
                row["dataset"] = dname
                w.writerow({k: row.get(k) for k in FIELDS})
                rows.append(row)
                print(f"{dname:26s} {fname:12s} max_abs={row['max_abs']:.3e} "
                      f"max_rel={row['max_rel']:.3e} exact={row['exact_hits']}/{row['n']}")
    big = data["log-uniform 1e-12..1e12"] + data["uniform[-100,100]"]
    for fname in names:
        bin_rows += bins(fname, big)
    with open(OUT / "accuracy_bins.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["format", "binade", "n", "max_abs", "mean_abs",
                                           "max_rel", "mean_rel"])
        w.writeheader()
        w.writerows(bin_rows)
    near_integer_sweep()
    print(f"\nwrote {args.out} ({len(rows)} rows) and {OUT / 'accuracy_bins.csv'}")




def near_integer_sweep() -> None:
    """Error as a function of the gap to the integer: the table the ring grid is for."""
    gaps = ["0.0000001", "0.000001", "0.00001", "0.0001", "0.001", "0.01", "0.05",
            "0.1", "0.2", "0.3", "0.4", "0.49"]
    names = ["p24", "a21h", "a21", "a21_fix", "a22", "a23", "posit32_es2"]
    rows = []
    for gap in gaps:
        d = Fraction(Decimal(gap))
        vals = []
        for n in range(1, 128):
            vals.append(Fraction(n) + d)
            vals.append(-(Fraction(n) + d))
        row = {"gap": gap}
        for name in names:
            fmt = FORMATS[name]
            errs = []
            for x in vals:
                v = fmt.decode_frac(fmt.encode_frac(x))
                if not isinstance(v, Fraction):
                    continue
                errs.append(abs(v - x))
            row[name + "_max_abs"] = float(max(errs)) if errs else float("nan")
            row[name + "_mean_abs"] = float(sum(errs) / len(errs)) if errs else float("nan")
        rows.append(row)
    fields = ["gap"] + [f"{n}_{m}" for n in names for m in ("max_abs", "mean_abs")]
    with open(OUT / "near_integer_by_gap.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT / 'near_integer_by_gap.csv'} ({len(rows)} gaps x {len(names)} formats)")


if __name__ == "__main__":
    main()

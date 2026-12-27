#!/usr/bin/env python3
"""T2 (precision profile) and T6 (threshold table) for every format.

T6 answers one question per format: at which residual d = 1-p does the stored
residual stop being useful (1 %, 10 %, 100 % relative error)? T2 is the curve
that explains the answer: the measured relative rounding error rho(x) of each
format over 2^-30 .. 2^30.

    python3 -m bztx.thresholds     # -> bztx/results/thresholds.json
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

from bztx.formats import FORMATS

OUT = pathlib.Path(__file__).resolve().parent / "results"
LEVELS = (0.01, 0.10, 1.0)


def _median_residual_error(fn, d, taps=7):
    """Median relative error of the stored residual over a small window in d."""
    errs = []
    for j in range(taps):
        dd = d * (1.0 + 2e-3 * (j - taps // 2))
        p = 1.0 - dd
        if p >= 1.0:
            errs.append(1.0)
            continue
        r = fn(np.array([p]))[0]
        errs.append(abs((1.0 - r) - dd) / dd)
    return float(np.median(errs))


def threshold_table(ds=None):
    ds = ds if ds is not None else np.logspace(math.log10(0.5), -17, 220)
    out = {}
    for name, (fn, nbytes, family) in FORMATS.items():
        curve = [(float(d), _median_residual_error(fn, d)) for d in ds]
        row = {"bytes": nbytes, "family": family, "levels": {}}
        for lvl in LEVELS:
            hit = None
            for (d0, e0), (d1, e1) in zip(curve, curve[1:], strict=False):
                if e0 <= lvl <= e1:                 # error grows as d shrinks
                    t = (lvl - e0) / (e1 - e0) if e1 > e0 else 0.0
                    hit = math.exp(math.log(d0) + t * (math.log(d1) - math.log(d0)))
                    break
            row["levels"][f"{int(lvl * 100)}pct"] = hit
        row["floor_err"] = min(e for _, e in curve)
        row["curve"] = curve[::4]
        out[name] = row
    return out


def taper_profile(points=61):
    """Measured relative rounding error rho(x) = |roundtrip(x) - x| / |x|."""
    xs = np.logspace(-30, 30, points)
    prof = {}
    for name, (fn, nbytes, family) in FORMATS.items():
        vals = []
        for x in xs:
            try:
                r = fn(np.array([x]))[0]
            except ValueError:              # outside the format's domain
                vals.append(float("nan"))
                continue
            vals.append(abs(r - x) / x if r == r and x else float("nan"))
        prof[name] = {"bytes": nbytes, "family": family,
                      "x": [float(v) for v in xs], "rho": [float(v) for v in vals]}
    return prof


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"thresholds": threshold_table(), "taper": taper_profile()}
    (OUT / "thresholds.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"{'format':<12} {'1%':>10} {'10%':>10} {'100%':>10} {'floor':>10}")
    for name, row in res["thresholds"].items():
        lv = row["levels"]
        def fmt(v):
            return "never" if v is None else f"{v:.2e}"
        print(f"{name:<12} {fmt(lv['1pct']):>10} {fmt(lv['10pct']):>10} "
              f"{fmt(lv['100pct']):>10} {row['floor_err']:>10.2e}")
    return res


if __name__ == "__main__":
    run()

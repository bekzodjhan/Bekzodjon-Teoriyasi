#!/usr/bin/env python3
"""P0 counter-tests: does the BZT-R32 advantage survive against the standard
remedies for low-precision accumulation?

Variants per test: float32 plain, float32 + Kahan, float32 + stochastic rounding
(deterministic van der Corput dither, unbiased like SR), float32 arithmetic with
a wide (float64) state, BZT-R32, float64.

    python3 -m bztx.countertests     # -> bztx/results/countertests.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from bench.formats import bzt32_decode, bzt32_encode

OUT = pathlib.Path(__file__).resolve().parent / "results"
F32 = np.float32


def vdc(k: int) -> float:
    """van der Corput radical inverse in base 2: deterministic, unbiased dither."""
    x, denom = 0.0, 1.0
    while k:
        denom *= 2.0
        k, r = divmod(k, 2)
        x += r / denom
    return x


def sr32(x: float, u: float) -> float:
    """Round x to binary32 with stochastic rounding driven by u in [0,1)."""
    a = F32(x)
    if float(a) == x:
        return x
    if float(a) > x:
        hi, lo = a, np.nextafter(a, F32(-np.inf), dtype=F32)
    else:
        lo, hi = a, np.nextafter(a, F32(np.inf), dtype=F32)
    w = (x - float(lo)) / (float(hi) - float(lo))
    return float(hi) if u < w else float(lo)


def kahan_add(s, c, y):
    """Kahan compensated addition in binary32: returns (s, c)."""
    y = F32(y)
    t = F32(F32(y - c) + s)
    c = F32(F32(t - s) - y)
    return float(t), float(c)


# --------------------------------------------------------------- test 1

def position_accumulation(steps_list=(10 ** 3, 10 ** 4, 10 ** 5), dt=1.0, target=0.2):
    """x += v*dt, v += a*dt; final relative error of x against the exact sum."""
    out = {}
    for name in ("float32", "f32_kahan", "f32_sr", "f32_wide_state", "bzt32", "float64"):
        rows = []
        for steps in steps_list:
            accel = 2.0 * target / (dt * dt * steps * (steps + 1.0))
            x, v, c, k = 0.0, 0.0, 0.0, 1
            for _ in range(steps):
                inc_v = accel * dt
                if name == "float32":
                    v = float(F32(v + F32(inc_v)))
                    x = float(F32(x + F32(v * dt)))
                elif name == "f32_kahan":
                    v, c = kahan_add(v, c, inc_v)
                    x, c2 = kahan_add(x, 0.0, v * dt)
                elif name == "f32_sr":
                    v = sr32(v + inc_v, vdc(k))
                    k += 1
                    x = sr32(x + v * dt, vdc(k))
                    k += 1
                elif name == "f32_wide_state":
                    v = float(F32(v + F32(inc_v)))       # narrow arithmetic
                    x = x + float(F32(v * dt))           # wide state
                elif name == "bzt32":
                    v = float(bzt32_decode(bzt32_encode(np.array([v + inc_v])))[0])
                    x = float(bzt32_decode(bzt32_encode(np.array([x + v * dt])))[0])
                else:
                    v = v + inc_v
                    x = x + v * dt
            n = np.arange(1, steps + 1, dtype=np.float64)
            exact = dt * dt * n * (n + 1.0) / 2.0 * accel
            rows.append({"steps": steps,
                         "final_rel_err": float(abs(x - exact[-1]) / exact[-1])})
        out[name] = rows
    return out


# --------------------------------------------------------------- test 2

def loss_accumulation(steps_list=(10 ** 3, 10 ** 4, 10 ** 5), p_target=1.0 - 1e-6):
    """Accumulate -log(p) over samples with p slightly below 1."""
    out = {}
    variants = ("float32", "f32_kahan", "f32_sr", "f32_wide_state", "f32_sr_wide",
                "bzt32", "bzt32_wide", "float64")
    for name in variants:
        rows = []
        for steps in steps_list:
            k_arr = np.arange(steps, dtype=np.float64)
            p = p_target - 1e-9 * np.sin(0.001 * k_arr)
            exact = float(np.sum(-np.log(p)))
            s, c, k = 0.0, 0.0, 1
            for j in range(steps):
                term = -np.log(p[j])
                if name == "float32":
                    s = float(F32(s + F32(term)))
                elif name == "f32_kahan":
                    s, c = kahan_add(s, c, term)
                elif name == "f32_sr":
                    s = sr32(s + term, vdc(k))
                    k += 1
                elif name == "f32_wide_state":
                    s = s + float(F32(term))
                elif name == "bzt32":
                    stored = float(bzt32_decode(bzt32_encode(np.array([p[j]])))[0])
                    s = float(F32(s + F32(-np.log(stored))))
                elif name == "bzt32_wide":
                    stored = float(bzt32_decode(bzt32_encode(np.array([p[j]])))[0])
                    s = s + (-np.log(stored))          # wide accumulator
                elif name == "f32_sr_wide":
                    stored = sr32(p[j], vdc(k))
                    k += 1
                    s = s + (-np.log(stored))          # wide accumulator
                else:
                    s = s + term
            rows.append({"steps": steps,
                         "rel_err": float(abs(s - exact) / abs(exact))})
        out[name] = rows
    return out


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"position": position_accumulation(), "loss": loss_accumulation()}
    (OUT / "countertests.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    for test in ("position", "loss"):
        print(f"\n== {test} ==")
        steps = [r["steps"] for r in next(iter(res[test].values()))]
        print(f"{'variant':<16}" + "".join(f"{s:>12}" for s in steps))
        for name, rows in res[test].items():
            key = "final_rel_err" if test == "position" else "rel_err"
            print(f"{name:<16}" + "".join(f"{r[key]:>12.2e}" for r in rows))
    return res


if __name__ == "__main__":
    run()

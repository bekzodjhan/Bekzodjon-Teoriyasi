#!/usr/bin/env python3
"""Runner: executes all measurements and writes results/results.json + CSV.

    python3 -m bench.run            # full run (~3-6 min on a laptop)
    python3 -m bench.run --quick    # small sizes, used by CI

Every number in the report is produced by this file. No randomness is used.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import platform
import sys
import time

import numpy as np

from . import tasks as T
from .formats import FORMATS, bzt32_encode, bzt32_decode, f32_roundtrip, posit_roundtrip

OUT = pathlib.Path(__file__).resolve().parent / "results"


def measure_speed(n_fast: int = 1_000_000, n_slow: int = 20_000):
    """Round-trip throughput of these reference implementations (not native code)."""
    x = (np.arange(n_fast, dtype=np.float64) + 0.5) / n_fast   # [0,1), deterministic
    rows = {}
    # float64 and float32 measured as store-into-buffer + read-back (a copy for f64)
    for name, np_dtype in (("float64", np.float64), ("float32", np.float32)):
        buf = np.empty(n_fast, dtype=np_dtype)
        t0 = time.perf_counter()
        for _ in range(3):
            buf[:] = x
            y = buf.astype(np.float64)
        el = (time.perf_counter() - t0) / 3
        rows[name] = {"values": n_fast, "seconds": el, "values_per_second": n_fast / el,
                      "measured": "store+readback"}
    t0 = time.perf_counter()
    for _ in range(3):
        bzt32_decode(bzt32_encode(x))
    el = (time.perf_counter() - t0) / 3
    rows["bzt32"] = {"values": n_fast, "seconds": el, "values_per_second": n_fast / el,
                     "measured": "encode+decode"}
    xs = x[:n_slow]
    t0 = time.perf_counter()
    posit_roundtrip(xs)
    el = time.perf_counter() - t0
    rows["posit32"] = {"values": n_slow, "seconds": el, "values_per_second": n_slow / el,
                       "measured": "encode+decode (scalar reference)"}
    t0 = time.perf_counter()
    posit_roundtrip(xs, 16, 2)
    el = time.perf_counter() - t0
    rows["posit16"] = {"values": n_slow, "seconds": el, "values_per_second": n_slow / el,
                       "measured": "encode+decode (scalar reference)"}
    return rows


def memory_scenario(agents: int = 1_000_000, state_len: int = 64):
    values = agents * state_len
    rows = {}
    for name, (_, nbytes) in FORMATS.items():
        rows[name] = {
            "bytes_per_value": nbytes,
            "total_bytes": values * nbytes,
            "total_gib": values * nbytes / 2 ** 30,
            "agents": agents,
            "state_len": state_len,
        }
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="small sizes for CI")
    args = ap.parse_args(argv)

    OUT.mkdir(exist_ok=True)
    q = args.quick
    t0 = time.time()

    results = {
        "meta": {
            "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "platform": platform.platform(),
            "quick": q,
            "note": "deterministic inputs; no RNG; reference Python implementations",
        },
        "formats": {name: {"bytes_per_value": nb} for name, (_, nb) in FORMATS.items()},
    }

    print("task A: probability residuals ...", flush=True)
    results["task_a"] = {
        "probability": T.task_a_probability(),
        "softmax": T.task_a_softmax(rows_n=200 if q else 2000),
        "cross_entropy": T.task_a_cross_entropy(steps=20_000 if q else 1_000_000),
    }

    print("task B: telemetry ...", flush=True)
    n_tele = 5_000 if q else 100_000
    results["task_b"] = {
        "samples": n_tele,
        "raw": T.task_b_telemetry(n=n_tele, mode="raw", posit_max=2_000 if q else 60_000),
        "delta": T.task_b_telemetry(n=n_tele, mode="delta", posit_max=2_000 if q else 60_000),
    }

    print("task C: guidance ...", flush=True)
    results["task_c"] = {
        "normalised_residual": T.task_c_normalised(n=2_000 if q else 50_000,
                                                   posit_max=1_000 if q else 40_000),
        "endpoint_margin": T.task_c_endpoint(ends=(1 - 1e-3, 1 - 1e-6, 1 - 1e-9),
                                             steps=1_000 if q else 200_000),
        "accumulation": T.task_c_accumulation(
            steps_list=(10 ** 3, 10 ** 4) if q else (10 ** 3, 10 ** 4, 10 ** 5)),
        "accumulation_long": T.task_c_accumulation_long(
            (10 ** 5, 10 ** 6) if q else (10 ** 6, 10 ** 7)),
        "small_sum": T.task_c_small_sum(n=20_000 if q else 1_000_000,
                                        posit_max=2_000 if q else 100_000),
    }

    print("speed ...", flush=True)
    results["speed"] = measure_speed(n_fast=100_000 if q else 1_000_000,
                                     n_slow=5_000 if q else 20_000)
    results["memory"] = memory_scenario()

    results["elapsed_sec"] = round(time.time() - t0, 1)
    path = OUT / ("results_quick.json" if q else "results.json")
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    write_csv(results, OUT / ("results_quick.csv" if q else "results.csv"))
    print("yozildi:", path, f"({results['elapsed_sec']} s)")
    return results


def write_csv(results: dict, path: pathlib.Path):
    import csv
    rows = []
    for r in results["task_a"]["probability"]:
        rows.append({"task": "a_probability", "format": r["format"], "key": f"1-p={r['one_minus_p_exact']:.3e}",
                     "metric": "residual_rel_err", "value": r["residual_rel_err"]})
    for name, s in results["task_a"]["softmax"].items():
        for metric in ("max_abs", "mean_abs", "rmse", "max_rel", "sum_drift"):
            rows.append({"task": "a_softmax", "format": name, "key": "all",
                         "metric": metric, "value": s[metric]})
    for name, s in results["task_a"]["cross_entropy"].items():
        if name.startswith("_"):
            continue
        rows.append({"task": "a_cross_entropy", "format": name, "key": f"steps={s['steps']}",
                     "metric": "rel_err", "value": s["rel_err"]})
    for mode in ("raw", "delta"):
        for ch, block in results["task_b"][mode].items():
            for name, s in block.items():
                for metric in ("max_abs", "mean_abs", "rmse", "max_rel", "mean_rel",
                               "bytes_per_value", "final_abs_err"):
                    rows.append({"task": f"b_{mode}", "format": name, "key": ch,
                                 "metric": metric, "value": s[metric]})
    for name, s in results["task_c"]["normalised_residual"].items():
        for metric in ("max_abs", "max_rel", "residual_rel_err_median"):
            rows.append({"task": "c_residual", "format": name, "key": "1-cos",
                         "metric": metric, "value": s[metric]})
    for r in results["task_c"]["endpoint_margin"]:
        rows.append({"task": "c_margin", "format": r["format"], "key": f"margin={r['margin_exact']:.0e}",
                     "metric": "margin_rel_err", "value": r["margin_rel_err"]})
    for name, rows_ in results["task_c"]["accumulation"].items():
        for r in rows_:
            rows.append({"task": "c_accumulation", "format": name, "key": f"steps={r['steps']}",
                         "metric": "final_rel_err", "value": r["final_rel_err"]})
    for name, r in results["speed"].items():
        rows.append({"task": "speed", "format": name, "key": f"n={r['values']}",
                     "metric": "values_per_second", "value": r["values_per_second"]})
    for name, r in results["memory"].items():
        rows.append({"task": "memory", "format": name, "key": "1M_agents_x64",
                     "metric": "total_gib", "value": r["total_gib"]})
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["task", "format", "key", "metric", "value"])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()

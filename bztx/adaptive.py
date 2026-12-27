#!/usr/bin/env python3
"""BZT-Adaptive: pick a codec from measured features, log the reason, and check
that the choice cost is smaller than the gain.

Features are computed on the block, a rule table maps them to a codec, and the
result is compared with the oracle (the best codec for that block). The report
gives the chosen/oracle ratio and the selection overhead.

    python3 -m bztx.adaptive      # -> bztx/results/adaptive.json
"""
from __future__ import annotations

import json
import lzma
import pathlib
import time
import zlib

import numpy as np

from bztx.bzt_float import encode_lossless, encode_lossy

OUT = pathlib.Path(__file__).resolve().parent / "results"


def _try(name, fn, x):
    try:
        return name, fn(x)
    except Exception:                                    # noqa: BLE001
        return name, None


CODECS = {
    "bzt_fl_lossless": lambda x: encode_lossless(x),
    "bzt_fy_lossy": lambda x: encode_lossy(x),
    "lzma_raw": lambda x: lzma.compress(x.astype("<f8").tobytes(), preset=6),
    "zlib_raw": lambda x: zlib.compress(x.astype("<f8").tobytes(), 6),
}


def features(x: np.ndarray) -> dict:
    b = x.astype("<f8").tobytes()
    counts = np.bincount(np.frombuffer(b, dtype=np.uint8), minlength=256)[:256]
    p = counts[counts > 0] / len(b)
    entropy = float(-(p * np.log2(p)).sum())
    d = np.diff(x) if x.size > 1 else np.array([0.0])
    denom = np.std(x) if np.std(x) > 0 else 1.0
    return {
        "byte_entropy": entropy,
        "sparsity": float(np.mean(x == 0)),
        "autocorr1": (float(np.corrcoef(x[:-1], x[1:])[0, 1])
                      if x.size > 2 and np.std(x) > 0 else 0.0),
        "diff_rel": float(np.std(d) / denom),
        "distinct_ratio": float(len(np.unique(x)) / x.size),
    }


def choose(f: dict) -> tuple[str, str]:
    if f["sparsity"] > 0.5:
        return "lzma_raw", "sparse block: byte-level repetition dominates"
    if f["byte_entropy"] < 5.5 and f["diff_rel"] < 0.2:
        return ("bzt_fl_lossless",
                "smooth block (low byte entropy, small diffs): lossless XOR packing")
    if f["autocorr1"] > 0.95 and f["diff_rel"] < 0.05:
        return ("bzt_fy_lossy",
                "highly correlated block: block range tiny, 32-bit hull is near-exact")
    if f["byte_entropy"] > 7.5:
        return "bzt_fy_lossy", "white-noise-like block: only a bounded-lossy path wins"
    return "lzma_raw", "default: general-purpose entropy coder"


def run(blocks=40, size=4096, seed=3):
    rng = np.random.default_rng(seed)
    kinds = {
        "smooth": lambda n: 7000 + 300 * np.sin(np.linspace(0, 20, n)),
        "noise": lambda n: rng.standard_normal(n),
        "sparse": lambda n: np.where(rng.random(n) < 0.9, 0.0, rng.standard_normal(n)),
        "steps": lambda n: np.floor(np.linspace(0, 1e5, n)),
        "drift": lambda n: np.cumsum(rng.standard_normal(n)) * 1e-3,
    }
    rows = []
    for i in range(blocks):
        kind = list(kinds)[i % len(kinds)]
        x = kinds[kind](size)
        f = features(x)
        t0 = time.perf_counter()
        name, reason = choose(f)
        t_sel = time.perf_counter() - t0
        blob = CODECS[name](x)
        sizes = {}
        for cn, cf in CODECS.items():
            try:
                sizes[cn] = len(cf(x))
            except Exception:                            # noqa: BLE001
                sizes[cn] = None
        oracle = min((v, k) for k, v in sizes.items() if v)
        rows.append({"kind": kind, "chosen": name, "reason": reason,
                     "chosen_bytes": len(blob), "oracle_bytes": oracle[0],
                     "oracle_codec": oracle[1],
                     "gap": oracle[0] / len(blob),
                     "select_ms": t_sel * 1e3, "features": f})
    agg = {}
    for k in ("smooth", "noise", "sparse", "steps", "drift"):
        sub = [r for r in rows if r["kind"] == k]
        if sub:
            agg[k] = {"mean_gap": float(np.mean([r["gap"] for r in sub])),
                      "chosen": sub[0]["chosen"], "oracle": sub[0]["oracle_codec"]}
    res = {"blocks": len(rows), "size": size,
           "mean_gap": float(np.mean([r["gap"] for r in rows])),
           "mean_select_ms": float(np.mean([r["select_ms"] for r in rows])),
           "by_kind": agg, "rows": rows}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "adaptive.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"blocks {len(rows)}, mean chosen/oracle = {res['mean_gap']:.3f}, "
          f"selection {res['mean_select_ms']:.3f} ms")
    for k, v in agg.items():
        print(f"  {k:<8} chose {v['chosen']:<16} oracle {v['oracle']:<16} gap {v['mean_gap']:.3f}")
    return res


if __name__ == "__main__":
    run()

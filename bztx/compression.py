#!/usr/bin/env python3
"""Compression benchmark: BZT-Float against real, installed codecs.

Baselines are the actual libraries, not re-implementations:
zfp (zfpy), Zstandard, LZ4, Blosc, LZMA, zlib. Every number below is measured on
this machine; ratios include headers and metadata.

    python3 -m bztx.compression      # -> bztx/results/compression.json
"""
from __future__ import annotations

import json
import lzma
import pathlib
import time
import zlib

import numpy as np

from bztx.bzt_float import decode_lossy, encode_lossless, encode_lossy, decode_lossless

OUT = pathlib.Path(__file__).resolve().parent / "results"


# ---------------------------------------------------------------- datasets

def datasets(n=100_000):
    rng = np.random.default_rng(20261223)
    t = np.linspace(0, 60, n)
    sat = 7000.0 + 300.0 * np.sin(0.01 * t) + 5.0 * np.sin(1.7 * t)
    orb = np.stack([7000 * np.cos(0.001 * t), 7000 * np.sin(0.001 * t),
                    600 * np.sin(0.01 * t)], axis=1).ravel()
    noise = rng.standard_normal(n)
    weights = np.round(rng.standard_normal(n) * 0.02, 4)
    sparse = np.where(rng.random(n) < 0.9, 0.0, rng.standard_normal(n))
    gps = np.stack([41.0 + 1e-4 * np.cumsum(rng.standard_normal(n)),
                    69.0 + 1e-4 * np.cumsum(rng.standard_normal(n))], axis=1).ravel()
    steps = np.floor(np.linspace(0, 1e6, n))            # monotone, big integers
    return {"telemetry": sat, "orbit": orb, "random": noise, "weights": weights,
            "sparse": sparse, "gps": gps, "counter": steps}


# ---------------------------------------------------------------- codecs

def _timed(fn, *a, repeat=3, **kw):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        out = fn(*a, **kw)
        best = min(best, time.perf_counter() - t0)
    return out, best


def codecs_for(x: np.ndarray):
    """name -> (compress, decompress) or None when the library is missing."""
    out = {"bzt_fl_lossless": (lambda a: encode_lossless(a),
                               lambda b: decode_lossless(b))}
    out["bzt_fy_lossy"] = (lambda a: encode_lossy(a), lambda b: decode_lossy(b)[0])
    raw = x.astype("<f8").tobytes()
    out["lzma_raw"] = (lambda a: lzma.compress(a.astype("<f8").tobytes(), preset=6),
                       lambda b: np.frombuffer(lzma.decompress(b), dtype="<f8"))
    out["zlib_raw"] = (lambda a: zlib.compress(a.astype("<f8").tobytes(), 6),
                       lambda b: np.frombuffer(zlib.decompress(b), dtype="<f8"))
    try:
        from numcodecs import Blosc, LZ4, Zstd
        z = Zstd(level=5)
        out["zstd_raw"] = (lambda a: z.encode(a.astype("<f8").tobytes()),
                           lambda b: np.frombuffer(z.decode(b), dtype="<f8"))
        l4 = LZ4()
        out["lz4_raw"] = (lambda a: l4.encode(a.astype("<f8").tobytes()),
                          lambda b: np.frombuffer(l4.decode(b), dtype="<f8"))
        bl = Blosc(cname="zstd", clevel=5, shuffle=Blosc.BITSHUFFLE)
        out["blosc_bitshuffle"] = (lambda a: bl.encode(a.astype("<f8").tobytes()),
                                   lambda b: np.frombuffer(bl.decode(b), dtype="<f8"))
    except Exception:                                     # noqa: BLE001
        pass
    try:
        import zfpy
        out["zfp_lossless"] = (lambda a: zfpy.compress_numpy(a.astype(np.float64), tolerance=0),
                               lambda b: zfpy.decompress_numpy(b))
        out["zfp_lossy"] = "deferred"                     # needs the BZT error as target
    except Exception:                                     # noqa: BLE001
        pass
    del raw
    return out


def run(n=100_000):
    OUT.mkdir(parents=True, exist_ok=True)
    results = {}
    for ds_name, x in datasets(n).items():
        row = {}
        base = codecs_for(x)
        # BZT lossy first: its achieved error becomes zfp's tolerance (fair fight)
        blob, t_enc = _timed(encode_lossy, x)
        rec, bound = decode_lossy(blob)
        bzt_err = float(np.max(np.abs(rec - x)))
        row["bzt_fy_lossy"] = {
            "bytes": len(blob), "ratio": x.nbytes / len(blob),
            "max_abs_err": bzt_err, "bound": bound, "bound_holds": bzt_err <= bound,
            "enc_mb_s": x.nbytes / t_enc / 1e6, "exact": False}
        try:
            import zfpy
            zb = zfpy.compress_numpy(x.astype(np.float64), tolerance=max(bzt_err, 1e-300))
            zr = zfpy.decompress_numpy(zb)
            row["zfp_lossy_same_err"] = {
                "bytes": len(zb), "ratio": x.nbytes / len(zb),
                "max_abs_err": float(np.max(np.abs(zr - x))), "exact": False}
            zb0 = zfpy.compress_numpy(x.astype(np.float64), tolerance=0)
            row["zfp_lossless"] = {"bytes": len(zb0), "ratio": x.nbytes / len(zb0),
                                   "exact": bool(np.array_equal(zfpy.decompress_numpy(zb0), x))}
        except Exception as e:                            # noqa: BLE001
            row["zfp"] = {"error": str(e)}
        for name, pair in base.items():
            if pair is None or pair == "deferred" or name in row:
                continue
            comp, dec = pair
            blob, t_enc = _timed(comp, x)
            back, t_dec = _timed(dec, blob)
            exact = bool(np.array_equal(np.asarray(back, dtype=np.float64), x))
            row[name] = {"bytes": len(blob), "ratio": x.nbytes / len(blob),
                         "exact": exact,
                         "max_abs_err": 0.0 if exact else float(
                             np.max(np.abs(np.asarray(back, dtype=np.float64) - x))),
                         "enc_mb_s": x.nbytes / t_enc / 1e6,
                         "dec_mb_s": x.nbytes / t_dec / 1e6}
        results[ds_name] = row
    (OUT / "compression.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    for ds, row in results.items():
        print(f"\n== {ds} ==")
        print(f"{'codec':<20}{'ratio':>8}{'MB/s':>9}{'max_err':>12}  exact")
        for name, r in sorted(row.items(), key=lambda kv: -kv[1].get("ratio", 0)):
            if "ratio" not in r:
                continue
            print(f"{name:<20}{r['ratio']:>8.2f}{r.get('enc_mb_s', 0):>9.1f}"
                  f"{r.get('max_abs_err', 0):>12.2e}  {r.get('exact', '')}")
    return results


if __name__ == "__main__":
    run()

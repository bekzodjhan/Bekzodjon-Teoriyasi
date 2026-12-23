"""Rate-distortion comparison: BZT-2L against ZFP and entropy codecs.

For each dataset and each target maximum error, the smallest BZT-2L setting that
meets the target is reported next to ZFP at the same tolerance. That is the only
fair way to compare a fixed-rate and a variable-rate codec.

    python3 -m bztx.rate_distortion      # -> bztx/results/rate_distortion.json
"""
from __future__ import annotations

import json
import lzma
import pathlib
import time

import numpy as np

from bztx.compression import datasets
from bztx.twolayer import decode, encode

OUT = pathlib.Path(__file__).resolve().parent / "results"
TARGETS = (1e-2, 1e-4, 1e-6)


def _zfp(x, tol):
    try:
        import zfpy
    except ImportError:
        return None
    t0 = time.perf_counter()
    blob = zfpy.compress_numpy(x.astype(np.float64), tolerance=tol)
    dt = time.perf_counter() - t0
    rec = zfpy.decompress_numpy(blob)
    return {"bytes": len(blob), "max_err": float(np.max(np.abs(rec - x))),
            "ms": dt * 1e3}


def _table_2l(x, targets, wraps=("none", "zstd", "lzma")):
    span = max(float(np.ptp(x)), 1e-30)
    rows = []
    for bits in range(9, 21):
        for residual in (False, True):
            for target in (targets if residual else (0.0,)):
                blob = encode(x, bits=bits, residual=residual,
                              rel_tol=target if residual else 0.0)
                try:
                    rec, _ = decode(blob)
                except ValueError:
                    continue
                err = float(np.max(np.abs(rec - x))) / span
                rows.append({"bits": bits, "residual": residual, "target": target,
                             "rel_err": err, "blob": blob})
    best = {t: None for t in targets}
    for row in rows:
        for target in targets:
            if row["rel_err"] <= target * 1.0000001:
                for wrap in wraps:
                    blob = row["blob"]
                    try:
                        if wrap == "zstd":
                            import zstandard as zstd_mod
                            b = zstd_mod.ZstdCompressor(level=19).compress(blob)
                        elif wrap == "lzma":
                            b = lzma.compress(blob, preset=6)
                        else:
                            b = blob
                    except Exception:               # noqa: BLE001
                        continue
                    z_match = _zfp(x, float(row["rel_err"]) * max(float(np.ptp(x)), 1e-30))
                    cand = {"bytes": len(b), "bits": row["bits"],
                            "residual": row["residual"], "wrap": wrap,
                            "rel_err": float(row["rel_err"]),
                            "max_err": row["rel_err"] * max(float(np.ptp(x)), 1e-30),
                            "zfp_at_same_err": None if z_match is None else {
                                "ratio": (x.size * 8) / z_match["bytes"],
                                "max_err": z_match["max_err"]}}
                    if best[target] is None or cand["bytes"] < best[target]["bytes"]:
                        best[target] = cand
    return best


def _unused_2l(x, target, wraps=("none", "zstd", "lzma")):
    best = None
    for bits in range(9, 21):
        for residual in (False, True):
            blob = encode(x, bits=bits, residual=residual, rel_tol=target / max(
                np.ptp(x), 1e-30))
            for wrap in wraps:
                if wrap == "none":
                    b = blob
                elif wrap == "zstd":
                    import zstandard as zstd_mod   # optional
                    b = zstd_mod.ZstdCompressor(level=19).compress(blob)
                else:
                    b = lzma.compress(blob, preset=6)
                try:
                    rec, _ = decode(blob)
                except ValueError:
                    continue
                err = float(np.max(np.abs(rec - x)))
                if err <= target * max(np.ptp(x), 1e-30) * 1.0000001:
                    cand = {"bytes": len(b), "bits": bits, "residual": residual,
                            "wrap": wrap, "max_err": err}
                    if best is None or cand["bytes"] < best["bytes"]:
                        best = cand
    return best


def run(n=50_000, targets=TARGETS):
    import lzma as _lzma  # noqa: F401
    out = {}
    for name, x in datasets(n).items():
        span = float(np.ptp(x)) or 1.0
        rows = []
        best = _table_2l(x, targets)
        for t in targets:
            z = _zfp(x, t)
            b = best.get(t)
            rows.append({"target_rel": t,
                         "zfp": None if z is None else {"ratio": (x.size * 8) / z["bytes"],
                                                        "max_err": z["max_err"]},
                         "bzt2l": None if not b else {"ratio": (x.size * 8) / b["bytes"],
                                                      "zfp_at_same_err": b.get("zfp_at_same_err"),
                                                      "bits": b["bits"],
                                                      "residual": b["residual"],
                                                      "wrap": b["wrap"],
                                                      "max_err": b["max_err"]}})
        out[name] = {"values": int(x.size), "range": span, "rows": rows}
        print(f"\n== {name} (range {span:.3g}) ==")
        print(f"{'target':>9}{'zfp':>9}{'bzt2l':>9}{'zfp@err':>9}{'bits':>6}{'res':>5}{'wrap':>7}")
        for r in rows:
            zr = "-" if r["zfp"] is None else f"{r['zfp']['ratio']:.2f}"
            br = "-" if r["bzt2l"] is None else f"{r['bzt2l']['ratio']:.2f}"
            bits = "-" if r["bzt2l"] is None else r["bzt2l"]["bits"]
            res = "-" if r["bzt2l"] is None else ("y" if r["bzt2l"]["residual"] else "n")
            wr = "-" if r["bzt2l"] is None else r["bzt2l"]["wrap"]
            zm = r["bzt2l"] and r["bzt2l"]["zfp_at_same_err"]
            zms = "-" if not zm else f"{zm['ratio']:.2f}"
            print(f"{r['target_rel']:>9.0e}{zr:>9}{br:>9}{zms:>9}{str(bits):>6}{res:>5}{wr:>7}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "rate_distortion.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    run()

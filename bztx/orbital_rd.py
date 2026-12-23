"""Rate-distortion on real spacecraft state vectors (JPL Horizons).

Position and velocity channels are coded separately, the way a mission would code
them. Two numbers per cell, because both matter:

  ratio  - bytes saved against float64
  err_km - worst absolute error of the decoded channel (km for X/Y/Z, km/s for V*)

Compared against ZFP at the same tolerance and against float32 truncation.

    python3 -m bztx.orbital_rd      # -> bztx/results/orbital.json
"""
from __future__ import annotations

import json
import lzma
import statistics as s
import pathlib
import time

import numpy as np

from bztx.orbital import TARGETS, TLES, load
from bztx.twolayer import decode, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
TARGETS_REL = (1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7)
ALL = list(TLES) + list(TARGETS)


def _zfp(x, tol):
    try:
        import zfpy
    except ImportError:
        return None
    blob = zfpy.compress_numpy(x, tolerance=tol)
    rec = zfpy.decompress_numpy(blob)
    return {"bytes": len(blob), "ratio": x.nbytes / len(blob),
            "err": float(np.max(np.abs(rec - x)))}


def _bzt(x, tol):
    blob, info = encode_best(x, tol, wrap=lambda b: lzma.compress(b, preset=6))
    packed = lzma.compress(blob, preset=6)
    rec, _ = decode(blob)
    return {"bytes": len(packed), "ratio": x.nbytes / len(packed),
            "err": float(np.max(np.abs(rec - x))),
            "block": info["block"], "bits": info["bits"],
            "residual": bool(info["residual"])}


def run():
    res = {"sources": {}, "channels": {}}
    for name in ALL:
        try:
            res["sources"][name] = json.loads(
                (pathlib.Path("data/horizons") / f"{name}.json").read_text())
        except FileNotFoundError:
            continue
    for name in res["sources"]:
        chans = load(name)
        for ch, x in chans.items():
            span = float(np.ptp(x)) or 1.0
            rows = []
            for tol in TARGETS_REL:
                t0 = time.perf_counter()
                b = _bzt(x, tol)
                dt = (time.perf_counter() - t0) * 1e3
                z = _zfp(x, tol * span)
                f32 = np.asarray(x, dtype=np.float32).astype(np.float64)
                rows.append({
                    "target_rel": tol,
                    "bzt2l": {**b, "search_ms": dt},
                    "zfp": None if z is None else {"ratio": x.nbytes / z["bytes"],
                                                   "err": z["err"]},
                    "float32": {"ratio": 2.0, "err": float(np.max(np.abs(f32 - x)))},
                })
            res["channels"][f"{name}.{ch}"] = {"n": int(x.size), "span": span,
                                               "rows": rows}
            line = " ".join(f"{r['bzt2l']['ratio']:6.2f}" for r in rows)
            zline = " ".join(f"{r['zfp']['ratio']:6.2f}" if r["zfp"] else "   -  " for r in rows)
            print(f"{name}.{ch:<3} n={x.size:<5} BZT {line} | ZFP {zline}  (1e-2 ... 1e-7)")
    res["matched_float32"] = matched_to_float32()
    res["summary"] = summarise(res)
    OUT.mkdir(exist_ok=True)
    (OUT / "orbital.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def summarise(res: dict) -> dict:
    """Median ratio per tolerance across every channel - the envelope table."""
    chans = list(res["channels"].values())
    per = []
    for i, tol in enumerate(r["target_rel"] for r in chans[0]["rows"]):
        b = [c["rows"][i]["bzt2l"]["ratio"] for c in chans]
        z = [c["rows"][i]["zfp"]["ratio"] for c in chans if c["rows"][i]["zfp"]]
        per.append({"tol": tol, "bzt_median": s.median(b), "zfp_median": s.median(z),
                    "bzt_over_zfp": s.median(b) / s.median(z)})
    m = res["matched_float32"].values()
    return {"per_tolerance": per, "channels": len(chans),
            "matched_float32_median_vs_f32": s.median([r["vs_float32"] for r in m]),
            "matched_float32_median_vs_zfp": s.median([r["vs_zfp"] for r in m])}


def matched_to_float32(verbose: bool = True):
    """Ratio at the *same absolute error* as float32 - the only fair single number.

    Float32 truncation is the default a mission ships today: half the bytes, and an
    error the mission already accepts. Asking "how many bytes does BZT-2L need to
    reach that same error" removes the tolerance choice from the comparison.
    """
    rows = {}
    for name in ALL:
        try:
            chans = load(name)
        except FileNotFoundError:
            continue
        for ch, x in chans.items():
            f32 = np.asarray(x, dtype=np.float32).astype(np.float64)
            err32 = float(np.max(np.abs(f32 - x)))
            span = float(np.ptp(x)) or 1.0
            if err32 <= 0:
                continue
            rel = err32 / span
            b = _bzt(x, rel * 1.0000001)
            z = _zfp(x, err32 * 1.0000001)
            rows[f"{name}.{ch}"] = {
                "float32_err": err32, "float32_ratio": 2.0,
                "bzt2l_ratio": b["ratio"], "bzt2l_err": b["err"],
                "zfp_ratio": None if z is None else z["ratio"],
                "vs_float32": b["ratio"] / 2.0,
                "vs_zfp": None if z is None else b["ratio"] / z["ratio"],
                "block": b["block"], "bits": b["bits"], "residual": b["residual"],
            }
            if verbose:
                zr = "n/a" if z is None else f"{b['ratio'] / z['ratio']:.2f}"
                print(f"{name}.{ch:<3} f32 xato {err32:9.3g} -> BZT {b['ratio']:6.2f}x "
                      f"(f32 dan {b['ratio'] / 2:5.2f}x, zfp dan {zr}x)")
    return rows


if __name__ == "__main__":
    run()

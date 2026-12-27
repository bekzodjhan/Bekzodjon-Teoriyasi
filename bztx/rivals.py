"""Every rival, on the same 30 channels, at the same delivered error.

`bztx/backends.py` answers "which entropy stage"; this answers "which codec". A comparison
that only names ZFP is not a comparison - ZFP is a fixed-rate-block transform from 2014 and
the scientific-compression field has moved. The rivals measured here:

    ZFP     fixed-accuracy mode, raw and wrapped in LZMA-6
    SZ3     absolute-error mode at the same absolute bound, raw and wrapped
    LZMA-9  generic byte compressor on the raw float64 bytes (no model at all)
    BZT-2L  the shipped taper, wrapped in LZMA-6
    BZT-2LP the predictive taper (`bztx/predictive.py`): Lorenzo residuals, then the taper

The protocol matters more than the code. BZT-2L's tolerance is a fraction of the channel's
**span**, so every rival is asked for the same absolute bound (tol * span), not for its own
favourite relative mode - otherwise SZ3 would be allowed 1 % of each *value* and win a
comparison it was never asked to run.

    python3 -m bztx.rivals            # -> bztx/results/rivals.json
    python3 -m bztx.rivals --quick    # six channels, for a smoke test
"""
from __future__ import annotations

import argparse
import json
import lzma
import pathlib
import platform
import statistics as st
import time

import numpy as np

from bztx import predictive
from bztx.orbital import TARGETS, TLES, load
from bztx.twolayer import decode, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
TOLS = (1e-2, 1e-3, 1e-4, 1e-5, 1e-6)
CHANS = ("X", "Y", "Z", "VX", "VY", "VZ")
WRAP = lambda b: lzma.compress(b, preset=6)      # noqa: E731 - the shipped wrapper


def _err(rec: np.ndarray, x: np.ndarray, span: float) -> float:
    return float(np.max(np.abs(rec - x))) / span


def _sz3(x: np.ndarray, bound: float):
    """SZ3 in absolute-error mode at a bound of `bound`; None when pysz is absent."""
    try:
        import pysz
    except ImportError:
        return None
    cfg = pysz.szConfig(x.shape)
    cfg.errorBoundMode = pysz.szErrorBoundMode.ABS
    cfg.absErrorBound = float(bound)
    comp, _ = pysz.sz.compress(x, cfg)
    rec, _ = pysz.sz.decompress(comp, x.dtype, x.shape)
    raw = comp.tobytes()
    return {"bytes": len(raw), "ratio": x.nbytes / len(raw),
            "wrapped_ratio": x.nbytes / len(WRAP(raw)),
            "max_err": _err(np.asarray(rec, dtype=np.float64), x,
                            float(np.ptp(x)) or 1.0)}


def _zfp(x: np.ndarray, bound: float):
    try:
        import zfpy
    except ImportError:
        return None
    comp = zfpy.compress_numpy(np.asarray(x, dtype=np.float64), tolerance=float(bound))
    rec = np.asarray(zfpy.decompress_numpy(comp), dtype=np.float64)
    span = float(np.ptp(x)) or 1.0
    return {"bytes": len(comp), "ratio": x.nbytes / len(comp),
            "wrapped_ratio": x.nbytes / len(WRAP(comp)),
            "max_err": _err(rec, x, span)}


def measure(x: np.ndarray, tol: float, backends: dict) -> dict:
    span = float(np.ptp(x)) or 1.0
    bound = tol * span
    row: dict = {"n": int(x.size), "span": span, "bound": bound}
    t0 = time.perf_counter()
    blob, info = encode_best(x, tol, wrap=WRAP)
    rec, _ = decode(blob)
    packed = WRAP(blob)            # encode_best sizes candidates with WRAP, it does not apply it
    row["bzt2l"] = {"bytes": len(packed), "ratio": x.nbytes / len(packed),
                    "max_err": _err(rec, x, span), "block": info["block"],
                    "bits": info["bits"], "residual": bool(info["residual"])}
    row["ms_bzt2l"] = round((time.perf_counter() - t0) * 1000, 1)

    t0 = time.perf_counter()
    pblob, pinfo = predictive.encode(x, tol)
    prec, _ = predictive.decode(pblob)
    row["bzt2lp"] = {"bytes": len(pblob), "ratio": x.nbytes / len(pblob),
                     "max_err": _err(prec, x, span), "order": pinfo["order"],
                     "block": pinfo["block"], "wrapper": pinfo["wrapper"]}
    row["ms_bzt2lp"] = round((time.perf_counter() - t0) * 1000, 1)

    row["zfp"] = backends["zfp"](x, bound)
    row["sz3"] = backends["sz3"](x, bound)
    raw = np.asarray(x, dtype="<f8").tobytes()
    row["lzma9_raw_bytes"] = {"bytes": len(lzma.compress(raw, preset=9)),
                              "ratio": x.nbytes / len(lzma.compress(raw, preset=9)),
                              "max_err": 0.0}
    return row


def _summary(channels: dict) -> dict:
    """Per tolerance: median ratio, and how often each codec beats the shipped BZT-2L."""
    out: dict = {}
    for tol in TOLS:
        key = f"{tol:.0e}"
        rows = [ch["rows"][key] for ch in channels.values() if key in ch["rows"]]
        out[key] = {}
        for codec in ("bzt2l", "bzt2lp", "zfp", "sz3", "lzma9_raw_bytes"):
            vals = []
            for r in rows:
                v = r.get(codec)
                if not v:
                    continue
                vals.append(v.get("wrapped_ratio", v.get("ratio")))
            if not vals:
                continue
            base = [r["bzt2l"]["ratio"] for r in rows if r.get(codec)]
            wins = sum(1 for a, b in zip(vals, base, strict=False) if a > b + 1e-12)
            out[key][codec] = {"median": st.median(vals), "min": min(vals),
                               "max": max(vals), "wins_vs_bzt2l": wins, "n": len(vals)}
    return out


def run(quick: bool = False) -> dict:
    names = (list(TLES) + list(TARGETS))
    if quick:
        names = names[:1]
    backends = {"zfp": _zfp, "sz3": _sz3}
    res = {"protocol": {
        "tolerance": "fraction of the channel span; every rival asked for the same absolute bound",
        "wrappers": "raw and wrapped: wrapped means LZMA-6 on the codec's own output",
        "channels": "X, Y, Z, VX, VY, VZ of the five envelope objects",
    }, "channels": {}}
    for name in names:
        chans = load(name)
        entry = {"channels": {}}
        for ch in CHANS:
            x = np.asarray(chans[ch], dtype=np.float64)
            x = x[np.isfinite(x)]
            rows = {}
            for tol in TOLS:
                rows[f"{tol:.0e}"] = measure(x, tol, backends)
            entry["channels"][ch] = {"n": int(x.size), "rows": rows}
            line = "  ".join(
                f"{t:.0e}: {rows[f'{t:.0e}']['bzt2lp']['ratio']:6.1f}"
                f"/{(rows[f'{t:.0e}']['sz3'] or {}).get('ratio', 0):6.1f}"
                for t in (1e-2, 1e-4))
            print(f"  {name}.{ch:<3} {line}  (bzt2lp/sz3)", flush=True)
        res["channels"][name] = entry

    flat = {}
    for name, entry in res["channels"].items():
        for ch, data in entry["channels"].items():
            flat[f"{name}.{ch}"] = data
    res["summary"] = _summary(flat)
    res["provenance"] = {"python": platform.python_version(), "numpy": np.__version__,
                         "producer": "python3 -m bztx.rivals"}
    for mod in ("zfpy", "pysz"):
        try:
            res["provenance"][mod] = __import__(mod).__version__
        except Exception:                        # noqa: BLE001
            res["provenance"][mod] = "unknown"
    measured = sum(1 for entry in res["channels"].values()
                   for data in entry["channels"].values()
                   for row in data["rows"].values()
                   for name in ("zfp", "sz3") if row.get(name))
    if not measured:
        raise SystemExit("neither zfpy nor pysz is installed: nothing to compare against")
    OUT.mkdir(exist_ok=True)
    (OUT / "rivals.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for tol, per in res["summary"].items():
        cells = "  ".join(f"{c} {v['median']:6.1f}x ({v['wins_vs_bzt2l']}/{v['n']})"
                          for c, v in per.items() if c != "bzt2l")
        print(f"  {tol}: {cells}")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    run(ap.parse_args().quick)

"""Spacecraft series longer than the 24-hour windows used in 6.10.

Every orbital channel in the envelope is one day or less, so nothing there says how the
ratio behaves over a year of a heliocentric cruise or a decade of a deep-space track.
Three real series are pulled from JPL Horizons at a coarser step and coded on their own:

    Parker Solar Probe   2024, 1 h     (8784 points, 6 channels)
    Moon (geocentric)    2024, 1 h     (8784 points, 6 channels)
    Voyager 1            2015-2025, 1 d (3653 points, 6 channels)

Tolerance is a fraction of each channel's span, as everywhere else.

    python3 -m bztx.orbital_long    # -> data/horizons/<name>_long.*, results/orbital_long.json
"""
from __future__ import annotations

import json
import lzma
import pathlib

import numpy as np

from bztx.orbital import fetch
from bztx.twolayer import decode, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
TOLS = (1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7)
LONG = {
    "Parker_long": {"command": "-96", "center": "500@10", "start": "2024-01-01",
                    "stop": "2025-01-01", "step": "1 h", "note": "heliocentric, 1 h, 1 year"},
    "Moon_long": {"command": "301", "center": "500@399", "start": "2024-01-01",
                  "stop": "2025-01-01", "step": "1 h", "note": "geocentric, 1 h, 1 year"},
    "Voyager1_long": {"command": "-31", "center": "500@10", "start": "2015-01-01",
                      "stop": "2025-01-01", "step": "1 d", "note": "heliocentric, 1 d, 10 years"},
}


def _rd(x, tol):
    z = lambda b: lzma.compress(b, preset=6)          # noqa: E731
    blob, info = encode_best(x, tol, wrap=z)
    rec, _ = decode(blob)
    span = float(np.ptp(x)) or 1.0
    row = {"bzt2l": {"ratio": x.nbytes / len(z(blob)), "block": info["block"],
                     "bits": info["bits"], "residual": bool(info["residual"]),
                     "max_err": float(np.max(np.abs(rec - x))) / span}}
    try:
        import zfpy
        zb = zfpy.compress_numpy(x, tolerance=tol * span)
        row["zfp"] = {"ratio": x.nbytes / len(zb)}
        # Symmetric protocol: BZT-2L is always wrapped, so ZFP gets the same backend. The raw
        # column stays for continuity, but only this one is a codec comparison.
        row["zfp_wrapped"] = {"ratio": x.nbytes / len(z(zb))}
    except Exception:                                 # noqa: BLE001
        row["zfp"] = None
        row["zfp_wrapped"] = None
    return row


def run(force: bool = False):
    res = {"series": {}}
    for name, cfg in LONG.items():
        info = fetch(name, cfg, force=force)
        from bztx.orbital import load
        chans = load(name)
        entry = {"spec": cfg, "points": info["points"], "sha256": info["sha256"], "rows": {}}
        for chan in ("X", "VX"):
            entry["rows"][chan] = {f"{t:.0e}": _rd(chans[chan], t) for t in TOLS}
        res["series"][name] = entry
        line = f"  {name:<14} n={info['points']:<6}"
        for t in ("1e-02", "1e-04", "1e-06"):
            r = entry["rows"]["X"][t]
            zfp = r.get("zfp")
            line += (f"  X {t}: {r['bzt2l']['ratio']:5.2f} "
                     f"(zfp {zfp['ratio']:4.2f})" if zfp
                     else f"  X {t}: {r['bzt2l']['ratio']:5.2f} (zfp   --)")
        print(line, flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "orbital_long.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    run()

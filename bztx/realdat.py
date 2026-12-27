"""Real spacecraft data: OMNI2 hourly solar-wind and geomagnetic indices.

Source: NASA/GSFC SPDF, `omni2_2024.dat` (public domain, no key required). The
committed sample under `data/` is the first 60 days; `--download` fetches the
full year.

What is measured on real data:
  1. rate-distortion of BZT-2L against ZFP on four real channels;
  2. the boundary question on Bz: how well is a small |Bz| (the quantity that
     decides whether a geomagnetic storm starts) preserved by each format.

    python3 -m bztx.realdat            # -> bztx/results/realdat.json
    python3 -m bztx.realdat --download # fetch the full year first
"""
from __future__ import annotations

import argparse
import json
import pathlib
import urllib.request

import numpy as np

from bench.formats import bzt32_decode, bzt32_encode, f32_roundtrip
from bztx.rate_distortion import _zfp
from bztx.twolayer import decode, encode_best

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = pathlib.Path(__file__).resolve().parent / "results"
URL = "https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_2024.dat"
SAMPLE = DATA / "omni2_2024_jan_feb.dat"

# 1-indexed OMNI2 hourly columns
# OMNI2_YYYY.DAT word numbers (1-indexed), from the official format description
# at spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2.text:
#   16 By GSM, 17 Bz GSM (nT), 24 proton density (N/cm^3), 25 flow speed (km/s),
#   29 flow pressure (nPa).
COLS = {"Bz_GSM": 17, "By_GSM": 16, "N_p": 24, "V_sw": 25, "P_dyn": 29}
FILL = {999.9, 9999.0, 99999.9, 999999.0, 9999999.0, 99999999.0, -9999.0}


def _ensure(which="sample", rows=1440):
    DATA.mkdir(parents=True, exist_ok=True)
    if which == "download":
        target = DATA / "omni2_2024.dat"
        if not target.exists():
            urllib.request.urlretrieve(URL, target)
        return target
    if not SAMPLE.exists():
        raw = urllib.request.urlopen(URL, timeout=120).read().decode("utf-8", "ignore")
        lines = raw.splitlines()[:rows]
        SAMPLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return SAMPLE


def load(path=None, channel="Bz_GSM"):
    path = path or _ensure()
    col = COLS[channel] - 1        # file is 1-indexed
    vals = []
    for line in pathlib.Path(path).read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split()
        if len(parts) <= col:
            continue
        try:
            v = float(parts[col])
        except ValueError:
            continue
        if v in FILL or abs(v) >= 99999.9:   # OMNI fill values
            continue
        vals.append(v)
    return np.asarray(vals, dtype=np.float64)


def boundary_test(x, name):
    """Absolute error of the value versus relative error of the residual."""
    span = float(np.ptp(x)) or 1.0
    u = (x - x.min()) / span                     # [0,1]
    out = {}
    near = np.abs(u - 1.0) < 1e-2                # values within 1 % of the top
    near0 = u < 1e-2
    for label, mask in (("near_top", near), ("near_zero", near0), ("all", np.ones_like(u, bool))):
        if mask.sum() < 10:
            continue
        uu = u[mask]
        rec_f32 = f32_roundtrip(uu)
        rec_bzt = bzt32_decode(bzt32_encode(uu))
        d = np.minimum(uu, 1.0 - uu)
        e32 = np.abs(rec_f32 - uu)
        ebz = np.abs(rec_bzt - uu)
        with np.errstate(divide="ignore", invalid="ignore"):
            r32 = np.where(d > 0, e32 / d, 0.0)
            rbz = np.where(d > 0, ebz / d, 0.0)
        out[label] = {"n": int(mask.sum()),
                      "f32_abs": float(e32.max()), "bzt_abs": float(ebz.max()),
                      "f32_rel_residual": float(r32.max()),
                      "bzt_rel_residual": float(rbz.max())}
    return out


def rd_compare(x, targets=(1e-2, 1e-3, 1e-4, 1e-5)):
    """Same search as everywhere else: encode_best scores lzma-6, the ratio mode.

    Earlier this loop only tried residual=True at block=1024, so it missed the
    residual-free winner on flow pressure and reported 8.89x where the shared
    search reports 10.32x. One code path, one number.
    """
    import lzma

    span = float(np.ptp(x)) or 1.0
    rows = []
    for t in targets:
        z = _zfp(x, t * span)
        blob, info = encode_best(x, t, wrap=lambda b: lzma.compress(b, preset=6))
        rec, _ = decode(blob)
        rows.append({"target_rel": t,
                     "zfp": None if z is None else {"ratio": (x.size * 8) / z["bytes"],
                                                    "max_err": z["max_err"] / span},
                     "bzt2l": {"ratio": (x.size * 8) / len(lzma.compress(blob, preset=6)),
                               "bits": info["bits"], "block": info["block"],
                               "residual": bool(info["residual"]),
                               "max_err": float(np.max(np.abs(rec - x))) / span}})
    return rows


def run(channels=("Bz_GSM", "V_sw", "N_p", "P_dyn"), path=None):
    res = {"source": "NASA/GSFC SPDF OMNI2 hourly, 2024",
           "file": str(path or SAMPLE), "channels": {}}
    for ch in channels:
        x = load(path, ch)
        if x.size < 100:
            continue
        res["channels"][ch] = {"n": int(x.size), "range": float(np.ptp(x)),
                               "rd": rd_compare(x), "boundary": boundary_test(x, ch)}
        print(f"\n== {ch} (n={x.size}, range {np.ptp(x):.4g}) ==")
        print(f"{'target':>9}{'zfp':>8}{'bzt2l':>8}{'bits':>6}")
        for r in res["channels"][ch]["rd"]:
            zr = "-" if r["zfp"] is None else f"{r['zfp']['ratio']:.2f}"
            br = "-" if r["bzt2l"] is None else f"{r['bzt2l']['ratio']:.2f}"
            bt = "-" if r["bzt2l"] is None else r["bzt2l"]["bits"]
            print(f"{r['target_rel']:>9.0e}{zr:>8}{br:>8}{str(bt):>6}")
        b = res["channels"][ch]["boundary"]["all"]
        print(f"  hamma: f32 abs {b['f32_abs']:.2e} / bzt abs {b['bzt_abs']:.2e}; "
              f"qoldiq f32 {b['f32_rel_residual']:.2e} / bzt {b['bzt_rel_residual']:.2e}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "realdat.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true")
    a = ap.parse_args()
    p = _ensure("download") if a.download else _ensure()
    run(path=p)

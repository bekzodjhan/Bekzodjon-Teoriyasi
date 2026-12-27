"""Ten years of OMNI2, extracted per channel, for a long-horizon test.

The 60-day sample in data/ is enough to compare codecs; it says nothing about how the
ratio behaves across solar minimum, maximum and the gaps between them. This pulls
omni2_2015..2024.dat, extracts the four channels used elsewhere, and keeps one npz plus
the SHA-256 of every raw file, so the extraction is reproducible without shipping 110 MB.

Raw downloads are cached in data/omni_cache (git-ignored); the npz is committed.

    python3 -m bztx.omni_long      # -> data/omni2_2015_2024.npz + .json, results/omni_long.json
"""
from __future__ import annotations

import hashlib
import json
import lzma
import pathlib
import time
import urllib.request

import numpy as np

from bztx.twolayer import decode, encode_best

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "omni_cache"
NPZ = ROOT / "data" / "omni2_2015_2024.npz"
META = ROOT / "data" / "omni2_2015_2024.json"
OUT = ROOT / "bztx" / "results"
BASE = "https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_{year}.dat"
YEARS = range(2015, 2025)
COLS = {"Bz_GSM": 17, "N_p": 24, "V_sw": 25, "P_dyn": 29}
FILL = {999.9, 9999.0, 99999.9, 999999.0, 9999999.0, 99999999.0, -9999.0}
TOLS = (1e-2, 1e-3, 1e-4)
# Three solar windows: minimum-to-maximum (2015-2018), maximum-to-minimum (2019-2022),
# the rising phase plus the last two years (2023-2024). A ratio that holds only on the
# full ten years but drifts between windows is a ratio that depends on the cycle.
WINDOWS = (("2015-2018", 2015, 2018), ("2019-2022", 2019, 2022), ("2023-2024", 2023, 2024))


def _download(year: int) -> pathlib.Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"omni2_{year}.dat"
    if not p.exists():
        with urllib.request.urlopen(BASE.format(year=year), timeout=300) as r:
            p.write_bytes(r.read())
    return p


def _extract(path: pathlib.Path) -> dict:
    out = {k: [] for k in COLS}
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split()
        if len(parts) <= max(COLS.values()) - 1:
            continue
        for name, col in COLS.items():
            try:
                v = float(parts[col - 1])
            except ValueError:
                out[name].append(np.nan)
                continue
            out[name].append(np.nan if (v in FILL or abs(v) >= 99999.9) else v)
    return {k: np.asarray(v, dtype=np.float64) for k, v in out.items()}


def build(force: bool = False) -> dict:
    if NPZ.exists() and META.exists() and not force:
        return json.loads(META.read_text())
    per_year, hashes = {}, {}
    for year in YEARS:
        p = _download(year)
        hashes[str(year)] = hashlib.sha256(p.read_bytes()).hexdigest()
        per_year[str(year)] = _extract(p)
        print(f"  {year}: {len(per_year[str(year)]['V_sw'])} soat  "
              f"sha256={hashes[str(year)][:12]}", flush=True)
    merged = {k: np.concatenate([per_year[str(y)][k] for y in YEARS]) for k in COLS}
    np.savez_compressed(NPZ, **merged)
    meta = {"source": "NASA/GSFC SPDF OMNI2, hourly, 2015-2024",
            "url": BASE.format(year="YYYY"),
            "retrieved": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "hours_per_channel": {k: int(v.size) for k, v in merged.items()},
            "valid_per_channel": {k: int(np.isfinite(v).sum()) for k, v in merged.items()},
            "sha256_raw": hashes, "columns": COLS}
    META.write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return meta


def load() -> dict:
    with np.load(NPZ) as z:
        return {k: z[k] for k in z.files}


def hours_per_year() -> dict:
    """OMNI2 is hourly and one record per hour, so a year has 8760 or 8784 records.

    The calendar is checked against the committed npz rather than assumed: if the sum
    ever disagrees with `hours_per_channel`, the file is not the ten-year merge and the
    windows would be silently offset.
    """
    import calendar

    return {y: (366 if calendar.isleap(y) else 365) * 24 for y in YEARS}


def split_windows(meta: dict, data: dict) -> dict:
    """Slice the merged series back into the year windows it was built from."""
    per_year = hours_per_year()
    total = {int(v) for v in meta["hours_per_channel"].values()}
    if total != {sum(per_year.values())}:
        raise SystemExit(f"hours_per_channel {total} != calendar {sum(per_year.values())}")
    out = {}
    for name, first, last in WINDOWS:
        lo = sum(per_year[y] for y in range(2015, first))
        hi = sum(per_year[y] for y in range(2015, last + 1))
        out[name] = {ch: x[lo:hi] for ch, x in data.items()}
    return out


def _measure(x: np.ndarray, tol: float) -> dict:
    blob, info = encode_best(x, tol, wrap=lambda b: lzma.compress(b, preset=6))
    packed = lzma.compress(blob, preset=6)
    rec, _ = decode(blob)
    return {"bzt2l": {"ratio": x.nbytes / len(packed), "block": info["block"],
                      "bits": info["bits"], "residual": bool(info["residual"]),
                      "max_err": float(np.max(np.abs(rec - x))) / (float(np.ptp(x)) or 1.0)}}


def _zfp_cell(rows: dict, t: str) -> str:
    """ZFP is optional: a missing zfpy must not crash the run that writes the JSON."""
    zfp = rows[t].get("zfp")
    return f"{zfp['ratio']:5.2f}" if zfp else "   --"


def run():
    meta = build()
    data = load()
    res = {"meta": meta, "channels": {}}
    for ch, x in data.items():
        x = x[np.isfinite(x)]
        rows = {}
        for tol in TOLS:
            blob, info = encode_best(x, tol, wrap=lambda b: lzma.compress(b, preset=6))
            packed = lzma.compress(blob, preset=6)
            rec, _ = decode(blob)
            row = {"bzt2l": {"ratio": x.nbytes / len(packed), "block": info["block"],
                             "bits": info["bits"], "residual": bool(info["residual"]),
                             "max_err": float(np.max(np.abs(rec - x))) / float(np.ptp(x))}}
            try:
                import zfpy
                zb = zfpy.compress_numpy(x, tolerance=tol * float(np.ptp(x)))
                row["zfp"] = {"ratio": x.nbytes / len(zb)}
                row["zfp_wrapped"] = {"ratio": x.nbytes / len(lzma.compress(zb, preset=6))}
            except Exception:                        # noqa: BLE001
                row["zfp"] = None
                row["zfp_wrapped"] = None
            rows[f"{tol:.0e}"] = row
        res["channels"][ch] = {"n": int(x.size), "rows": rows}
        print(f"  {ch:<7} n={x.size:<7} " + "  ".join(
            f"{t}: {rows[t]['bzt2l']['ratio']:6.2f} (zfp {_zfp_cell(rows, t)})"
            for t in rows), flush=True)
    res["windows"] = {}
    spread = {}
    for name, _first, _last in WINDOWS:
        res["windows"][name] = {}
        for ch, seg in split_windows(meta, data)[name].items():
            seg = seg[np.isfinite(seg)]
            rows = {f"{tol:.0e}": _measure(seg, tol) for tol in TOLS}
            res["windows"][name][ch] = {"n": int(seg.size), "rows": rows}
            print(f"  {name} {ch:<7} n={seg.size:<7} " + "  ".join(
                f"{t}: {rows[t]['bzt2l']['ratio']:6.2f}" for t in rows), flush=True)
    for ch in data:
        for tol in TOLS:
            vals = [res["windows"][w][ch]["rows"][f"{tol:.0e}"]["bzt2l"]["ratio"]
                    for w, _f, _l in WINDOWS]
            spread[f"{ch}@{tol:.0e}"] = {"min": min(vals), "max": max(vals),
                                         "spread_pct": 100 * (max(vals) / min(vals) - 1)}
    res["window_spread"] = spread
    print("  windows: worst spread "
          f"{max(v['spread_pct'] for v in spread.values()):.1f} % "
          f"({max(spread, key=lambda k: spread[k]['spread_pct'])})", flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "omni_long.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    run()

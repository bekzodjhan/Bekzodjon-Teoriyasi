"""Real spacecraft state vectors from two public sources.

Deep space and the Moon: NASA/JPL Horizons (no spiceypy, no NAIF kernel needed -
Horizons answers with the vectors and the frame). Earth orbiters: real TLEs from
SatNOGS, propagated with SGP4, because Horizons does not carry routine LEO catalog
entries - its body id 25544 is an asteroid, not the ISS.

    python3 -m bztx.orbital      # -> data/horizons/*.txt, data/orbital/*.npz, index.json

Provenance per file: request, retrieval time, SHA-256 of the raw response/TLE.
Sources: ssd.jpl.nasa.gov/horizons (public), db.satnogs.org (public, TLE source
Space-Track.org).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import time
import urllib.parse
import urllib.request

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "horizons"
NPZ = ROOT / "data" / "orbital"
API = "https://ssd.jpl.nasa.gov/api/horizons.api"

TARGETS = {
    "Parker": {"command": "-96", "center": "500@10", "start": "2024-01-01",
               "stop": "2024-03-01", "step": "30 m", "note": "heliocentric, 30 min"},
    "Moon": {"command": "301", "center": "500@399", "start": "2024-01-01",
             "stop": "2024-02-01", "step": "30 m", "note": "geocentric, 30 min"},
    "Voyager1": {"command": "-31", "center": "500@10", "start": "2023-01-01",
                 "stop": "2024-01-01", "step": "6 h", "note": "heliocentric, 6 h"},
}


def _request(cfg) -> str:
    params = {
        "format": "text", "COMMAND": f"'{cfg['command']}'", "MAKE_EPHEM": "'YES'",
        "EPHEM_TYPE": "'VECTORS'", "CENTER": f"'{cfg['center']}'",
        "START_TIME": f"'{cfg['start']}'", "STOP_TIME": f"'{cfg['stop']}'",
        "STEP_SIZE": f"'{cfg['step']}'", "VEC_TABLE": "'2'", "OUT_UNITS": "'KM-S'",
        "REF_PLANE": "'FRAME'", "CSV_FORMAT": "'YES'", "VEC_LABELS": "'YES'",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=90) as r:
        return r.read().decode("utf-8", "replace")


def _parse(text: str):
    """X, Y, Z, VX, VY, VZ from the $$SOE..$$EOE block (CSV_FORMAT)."""
    if "$$SOE" not in text or "$$EOE" not in text:
        raise ValueError("no ephemeris block in the response")
    body = text.split("$$SOE", 1)[1].split("$$EOE", 1)[0]
    rows = []
    for line in body.strip().splitlines():
        parts = [p.strip().strip('"') for p in line.split(",")]
        if len(parts) < 8:
            continue
        try:
            vals = [float(p) for p in parts[2:8]]
        except ValueError:
            continue
        if all(np.isfinite(vals)):
            rows.append(vals)
    if not rows:
        raise ValueError("no numeric vectors parsed")
    a = np.asarray(rows, dtype=np.float64)
    return {k: a[:, i] for i, k in enumerate(("X", "Y", "Z", "VX", "VY", "VZ"))}


def fetch(name: str, cfg: dict, force: bool = False) -> dict:
    RAW.mkdir(parents=True, exist_ok=True)
    NPZ.mkdir(parents=True, exist_ok=True)
    txt = RAW / f"{name}.txt"
    meta = RAW / f"{name}.json"
    npz = NPZ / f"{name}.npz"
    if npz.exists() and not force:
        return json.loads(meta.read_text())
    text = _request(cfg)
    chans = _parse(text)
    txt.write_text(text, encoding="utf-8")
    np.savez_compressed(npz, **chans)
    info = {"target": name, "spec": cfg, "points": int(len(chans["X"])),
            "retrieved": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "sha256": hashlib.sha256(text.encode()).hexdigest(),
            "bytes": len(text)}
    meta.write_text(json.dumps(info, indent=1), encoding="utf-8")
    return info


def load(name: str) -> dict:
    with np.load(NPZ / f"{name}.npz") as z:
        return {k: z[k].astype(np.float64) for k in z.files}


TLES = {
    "ISS": {"norad": 25544, "hours": 24, "step_s": 10, "note": "LEO, TLE+SGP4, 10 s"},
    "GOES16": {"norad": 41866, "hours": 24, "step_s": 60, "note": "GEO, TLE+SGP4, 60 s"},
}


def _fetch_tle(norad: int):
    url = f"https://db.satnogs.org/api/tle/?format=json&limit=1&norad_cat_id={norad}"
    with urllib.request.urlopen(url, timeout=60) as r:
        raw = r.read().decode()
    data = json.loads(raw)
    if not data:
        raise ValueError(f"no TLE for NORAD {norad}")
    return raw, data[0]["tle1"], data[0]["tle2"]


def fetch_tle(name: str, cfg: dict, force: bool = False) -> dict:
    """SGP4 propagation of a real TLE (TEME, km and km/s)."""
    from sgp4.api import Satrec

    RAW.mkdir(parents=True, exist_ok=True)
    NPZ.mkdir(parents=True, exist_ok=True)
    txt = RAW / f"{name}_tle.txt"
    meta = RAW / f"{name}.json"
    npz = NPZ / f"{name}.npz"
    if npz.exists() and not force:
        return json.loads(meta.read_text())
    raw, l1, l2 = _fetch_tle(cfg["norad"])
    txt.write_text(l1 + "\n" + l2 + "\n", encoding="utf-8")
    sat = Satrec.twoline2rv(l1, l2)
    epoch = sat.jdsatepoch + sat.jdsatepochF
    n = int(cfg["hours"] * 3600 / cfg["step_s"]) + 1
    times = epoch + np.arange(n) * (cfg["step_s"] / 86400.0)
    jd = np.floor(times)
    err, pos, vel = sat.sgp4_array(jd, times - jd)
    if np.any(err != 0):
        raise ValueError(f"SGP4 error codes present: {sorted(set(err.tolist()))}")
    chans = {"X": pos[:, 0], "Y": pos[:, 1], "Z": pos[:, 2],
             "VX": vel[:, 0], "VY": vel[:, 1], "VZ": vel[:, 2]}
    np.savez_compressed(npz, **chans)
    info = {"target": name, "source": "SatNOGS TLE + SGP4", "spec": cfg,
            "tle": [l1, l2], "points": int(n),
            "retrieved": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "sha256": hashlib.sha256((l1 + l2).encode()).hexdigest(),
            "bytes": len(raw)}
    meta.write_text(json.dumps(info, indent=1), encoding="utf-8")
    return info


def run(force: bool = False) -> list[dict]:
    out = []
    for name, cfg in TLES.items():
        try:
            info = fetch_tle(name, cfg, force=force)
            print(f"  ✓ {name:<9} {info['points']:>5} nuqta  TLE sha256={info['sha256'][:12]}")
            out.append(info)
        except Exception as e:                       # noqa: BLE001
            print(f"  ✗ {name}: {e}")
    for name, cfg in TARGETS.items():
        try:
            info = fetch(name, cfg, force=force)
            print(f"  ✓ {name:<9} {info['points']:>5} nuqta  {info['bytes']:>7} bayt  "
                  f"sha256={info['sha256'][:12]}")
            out.append(info)
        except Exception as e:                       # noqa: BLE001
            print(f"  ✗ {name}: {e}")
    (RAW / "index.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    run()

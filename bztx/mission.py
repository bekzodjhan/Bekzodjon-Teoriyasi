"""Two mission conditions the envelope in 6.10 did not cover: gaps, and attitude.

Gaps: a ground station does not see a satellite every pass, so the archive has holes.
Here real ISS state vectors are decimated in blocks (keep a burst, drop the rest) and
the ratio is re-measured. Nothing is interpolated - the gaps stay gaps, which is what
the codec has to cope with.

Attitude: the LVLH (local vertical / local horizontal) frame is the one flight software
uses for pointing. Its quaternion is derived here from the same real position and
velocity, so it is a real attitude profile in everything but name - and it is a
normalised four-vector, a shape the state-vector channels never exercise.

    python3 -m bztx.mission        # -> bztx/results/mission.json
"""
from __future__ import annotations

import json
import lzma
import pathlib

import numpy as np

from bztx.orbital import load
from bztx.twolayer import decode, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
TOLS = (1e-2, 1e-3, 1e-4, 1e-5)


def lvlh_quaternion(pos: np.ndarray, vel: np.ndarray) -> np.ndarray:
    """Rotation from LVLH to the source frame as a (n, 4) array of w, x, y, z."""
    r = pos / np.linalg.norm(pos, axis=1, keepdims=True)
    h = np.cross(pos, vel)
    z = -h / np.linalg.norm(h, axis=1, keepdims=True)
    y = np.cross(z, r)
    rot = np.stack([r, y, z], axis=2)                  # columns are the LVLH axes
    tr = rot[:, 0, 0] + rot[:, 1, 1] + rot[:, 2, 2]
    q = np.empty((pos.shape[0], 4))
    w = np.sqrt(np.maximum(1.0 + tr, 0.0)) / 2.0
    q[:, 0] = w
    q[:, 1] = (rot[:, 2, 1] - rot[:, 1, 2]) / (4.0 * w)
    q[:, 2] = (rot[:, 0, 2] - rot[:, 2, 0]) / (4.0 * w)
    q[:, 3] = (rot[:, 1, 0] - rot[:, 0, 1]) / (4.0 * w)
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def decimate(x: np.ndarray, keep: int, drop: int) -> np.ndarray:
    """Keep `keep` samples, drop `drop`, repeat - a ground-station pass pattern."""
    idx, i = [], 0
    while i < x.size:
        idx.extend(range(i, min(i + keep, x.size)))
        i += keep + drop
    return x[np.asarray(idx)]


def _rd(x, tol):
    z = lambda b: lzma.compress(b, preset=6)         # noqa: E731
    blob, info = encode_best(x, tol, wrap=z)
    rec, _ = decode(blob)
    span = float(np.ptp(x)) or 1.0
    row = {"bzt2l": {"ratio": x.nbytes / len(z(blob)), "block": info["block"],
                     "bits": info["bits"], "residual": bool(info["residual"]),
                     "max_err": float(np.max(np.abs(rec - x))) / span}}
    try:
        import zfpy
        zb = zfpy.compress_numpy(x, tolerance=tol * span)
        rec_z = zfpy.decompress_numpy(zb)
        row["zfp"] = {"ratio": x.nbytes / len(zb),
                      "max_err": float(np.max(np.abs(rec_z - x))) / span}
    except Exception:                                # noqa: BLE001
        row["zfp"] = None
    return row


def run():
    res = {"gaps": {}, "attitude": {}}
    iss = load("ISS")
    pos = np.stack([iss["X"], iss["Y"], iss["Z"]], axis=1)
    vel = np.stack([iss["VX"], iss["VY"], iss["VZ"]], axis=1)

    print("bo'shliqlar (ISS.X, 10 s):")
    for keep, drop in ((10, 0), (10, 10), (10, 30), (5, 25), (3, 27)):
        g = decimate(iss["X"], keep, drop)
        label = f"keep{keep}_drop{drop}"
        res["gaps"][label] = {"n": int(g.size), "rd": {}}
        line = f"  {label:<12} n={g.size:<5}"
        for tol in TOLS:
            row = _rd(g, tol)
            res["gaps"][label]["rd"][f"{tol:.0e}"] = row
            line += f"  {tol:.0e}: {row['bzt2l']['ratio']:6.2f} (zfp {row['zfp']['ratio']:5.2f})"
        print(line)

    print("\nLVLH kvaternionlari (real ISS holatidan):")
    q = lvlh_quaternion(pos, vel)
    assert np.allclose(np.linalg.norm(q, axis=1), 1.0, atol=1e-12)
    for i, name in enumerate(("qw", "qx", "qy", "qz")):
        res["attitude"][name] = {"n": int(q.shape[0]), "rd": {}}
        line = f"  {name:<3}"
        for tol in TOLS:
            row = _rd(q[:, i], tol)
            res["attitude"][name]["rd"][f"{tol:.0e}"] = row
            line += f"  {tol:.0e}: {row['bzt2l']['ratio']:6.2f} (zfp {row['zfp']['ratio']:5.2f})"
        print(line)

    OUT.mkdir(exist_ok=True)
    (OUT / "mission.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    run()

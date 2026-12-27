"""Per-channel versus one-file ratios for the five objects, both codecs, one backend.

This module produces `results/multi_channel.json`, the file behind the per-object table.
It existed as a JSON with no producer for one release, which is the same defect as a
number copied by hand: nobody can say what protocol made it. The five columns are:

    bzt_sep           per-channel streams, each wrapped in LZMA-6, median of the six ratios
    bzt_multi         the six streams joined and wrapped once
    zfp_1d            per-channel ZFP streams at the same relative tolerance, median
    zfp_2d            one ZFP call on the 6xN array with a single absolute tolerance
    zfp_2d_normalised one ZFP call on the 6xN array, each channel divided by its own span

`zfp_2d` is the unfair-but-common baseline (one tolerance cannot mean anything across
channels in km and km/s); it is kept to show what normalising buys. Every BZT stream is
searched with the wrapper applied, because that is the size being reported.

    python3 -m bztx.multi_channel     # -> bztx/results/multi_channel.json
"""
from __future__ import annotations

import json
import lzma
import pathlib
import statistics as st

import numpy as np

from bztx.orbital import TARGETS, TLES, load
from bztx.twolayer import encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
CHANS = ("X", "Y", "Z", "VX", "VY", "VZ")
TOLS = (1e-2, 1e-3, 1e-4)


def run():
    try:
        import zfpy
    except ImportError as exc:                                  # pragma: no cover
        raise SystemExit("multi_channel needs zfpy for the ZFP columns") from exc

    res = {}
    for name in list(TLES) + list(TARGETS):
        chans = load(name)
        raw = int(sum(chans[c].nbytes for c in CHANS))
        arr = np.stack([chans[c] for c in CHANS]).astype(np.float64)
        span = np.ptp(arr, axis=1, keepdims=True)
        res[name] = {}
        for tol in TOLS:
            blobs, bzt_sep, zfp_1d = [], [], []
            for c in CHANS:
                x = chans[c]
                blob, _ = encode_best(x, tol, wrap=lambda b: lzma.compress(b, preset=6))
                blobs.append(blob)
                bzt_sep.append(x.nbytes / len(lzma.compress(blob, preset=6)))
                z = zfpy.compress_numpy(x.astype(np.float64),
                                        tolerance=tol * (float(np.ptp(x)) or 1.0))
                zfp_1d.append(x.nbytes / len(z))
            joined = lzma.compress(b"".join(blobs), preset=6)
            res[name][f"{tol:.0e}"] = {
                "bzt_sep": st.median(bzt_sep),
                "bzt_multi": raw / len(joined),
                "zfp_1d": st.median(zfp_1d),
                "zfp_2d": raw / len(zfpy.compress_numpy(arr, tolerance=tol)),
                "zfp_2d_normalised": raw / len(zfpy.compress_numpy(arr / span, tolerance=tol))}
        print(f"  {name} tayyor", flush=True)

    OUT.mkdir(exist_ok=True)
    (OUT / "multi_channel.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(f"\n  {'object':<10}" + "".join(f"{t:>9}" for t in TOLS))
    for name, per in res.items():
        print(f"  {name:<10}" + "".join(f"{per[f'{t:.0e}']['bzt_multi']:9.2f}" for t in TOLS))
    return res


if __name__ == "__main__":
    run()

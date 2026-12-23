"""Block-size and configuration search: what the encoder gains by choosing, not guessing.

For every dataset and target the same codec is run across the block ladder with the
smallest (bits, residual) that meets the target, then the search is allowed to pick
the block size as well. Both shipping wrappers are reported.

    python3 -m bztx.block_search      # -> bztx/results/block_search.json
"""
from __future__ import annotations

import json
import lzma
import pathlib
import time

import numpy as np

from bztx.compression import datasets
from bztx.realdat import load
from bztx.twolayer import decode, encode, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
BLOCKS = (512, 1024, 2048, 4096, 8192, 16384)
TARGETS = (1e-2, 1e-4)


def _wrap(blob, name):
    if name == "zstd":
        import zstandard as zstd

        return zstd.ZstdCompressor(level=3).compress(blob)
    if name == "lzma":
        return lzma.compress(blob, preset=6)
    return blob


def _fixed_block(x, target, block):
    """Smallest stream at a fixed block size (bits 9..19, residual on/off)."""
    span = max(float(np.ptp(x)), 1e-30)
    pick = None
    for bits in range(9, 20):
        for residual in (False, True):
            tol = target if residual else 0.0
            blob = encode(x, bits=bits, block=block, residual=residual, rel_tol=tol)
            rec, _ = decode(blob)
            if float(np.max(np.abs(rec - x))) / span > target * 1.0000001:
                continue
            for wrap in ("zstd", "lzma"):
                w = _wrap(blob, wrap)
                key = (wrap, len(w))
                if pick is None or key[1] < pick[wrap][0]:
                    pick = pick or {"zstd": (1 << 62,), "lzma": (1 << 62,)}
                    pick[wrap] = (len(w), bits, residual)
    return pick


def _datasets():
    out = {"telemetry": 7000 + 300 * np.sin(np.linspace(0, 40, 50_000))
                      + 5 * np.sin(np.linspace(0, 900, 50_000))}
    for name, arr in datasets().items():
        if name in ("sparse", "weights", "random", "counter", "gps"):
            out[name] = np.asarray(arr, dtype=np.float64)
    for ch in ("Bz_GSM", "N_p", "P_dyn"):
        out[ch] = load(channel=ch)
    return out


def run():
    res = {"blocks": list(BLOCKS), "targets": list(TARGETS), "datasets": {}}
    for name, x in _datasets().items():
        entry = {"n": int(x.size), "targets": {}}
        for target in TARGETS:
            ladder = {}
            for block in BLOCKS:
                if block > x.size:
                    continue
                pick = _fixed_block(x, target, block)
                if pick:
                    ladder[block] = {w: {"ratio": x.nbytes / pick[w][0],
                                         "bits": pick[w][1],
                                         "residual": bool(pick[w][2])}
                                     for w in ("zstd", "lzma")}
            t0 = time.perf_counter()
            row = {}
            for wrap in ("zstd", "lzma"):
                blob, info = encode_best(x, target, wrap=lambda b, w=wrap: _wrap(b, w))
                row[wrap] = {"ratio": x.nbytes / len(_wrap(blob, wrap)),
                             "block": info["block"], "bits": info["bits"],
                             "residual": bool(info["residual"])}
            row["search_ms"] = (time.perf_counter() - t0) * 1e3
            entry["targets"][f"{target:.0e}"] = {"ladder": ladder, "best": row}
            print(f"{name:<10}{target:>8.0e}  zstd {row['zstd']['ratio']:7.2f}x "
                  f"(blok {row['zstd']['block']})  lzma {row['lzma']['ratio']:7.2f}x "
                  f"(blok {row['lzma']['block']})  {row['search_ms']:.0f} ms")
        res["datasets"][name] = entry
    OUT.mkdir(exist_ok=True)
    (OUT / "block_search.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    run()

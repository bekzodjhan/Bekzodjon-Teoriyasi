"""Which entropy backend should ship? Same streams, five compressors.

The ratio numbers in this paper use LZMA preset 6 because that is what the shipping
`bzt2l` wrapper does. LZMA-6 is slow (single-digit MB/s), so the practical question for
anyone embedding the codec is whether a modern backend buys back speed without losing
ratio. Each stream is compressed by every backend at its default setting and at the
highest practical level, and the ratio is reported against the raw float64 bytes.

    python3 -m bztx.backends        # -> bztx/results/backends.json
"""
from __future__ import annotations

import json
import lzma
import pathlib
import time

import numpy as np

from bztx.orbital import load
from bztx.twolayer import encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
TOL = 1e-2
CHANNELS = (("ISS", "X"), ("Moon", "X"), ("Voyager1", "X"), ("GOES16", "X"))


def _backends():
    out = {"lzma6": lambda b: lzma.compress(b, preset=6),
           "lzma9": lambda b: lzma.compress(b, preset=9),
           "zlib9": lambda b: __import__("zlib").compress(b, 9)}
    try:
        import zstandard as zstd
        out["zstd19"] = lambda b: zstd.ZstdCompressor(level=19).compress(b)
        out["zstd22"] = lambda b: zstd.ZstdCompressor(level=22).compress(b)
    except ImportError:
        pass
    try:
        import brotli
        out["brotli11"] = lambda b: brotli.compress(b, quality=11)
    except ImportError:
        pass
    return out


def run():
    res = {"tol": TOL, "channels": {}}
    for target, chan in CHANNELS:
        x = load(target)[chan]
        blob, info = encode_best(x, TOL, wrap=lambda b: lzma.compress(b, preset=6))
        row = {"bits": info["bits"], "block": info["block"],
               "residual": bool(info["residual"]), "raw_bytes": int(x.nbytes)}
        for name, fn in _backends().items():
            t0 = time.perf_counter()
            packed = fn(blob)
            dt = time.perf_counter() - t0
            row[name] = {"bytes": len(packed), "ratio": x.nbytes / len(packed),
                         "ms": round(dt * 1000, 2)}
        res["channels"][f"{target}.{chan}"] = row
        best = max((k for k in row if isinstance(row[k], dict)), key=lambda k: row[k]["ratio"])
        print(f"  {target+'.'+chan:<12} " + "  ".join(
            f"{k} {row[k]['ratio']:5.2f}x/{row[k]['ms']:6.1f}ms"
            for k in row if isinstance(row[k], dict)) + f"  -> {best}", flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "backends.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    run()

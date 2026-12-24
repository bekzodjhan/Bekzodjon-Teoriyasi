"""Should the exponent be its own stream? Measure before changing the format.

The base layer is one bit-plane blob: side, 5 exponent bits and mbits mantissa bits,
all interleaved by plane and handed to LZMA as a unit. The obvious optimisation is to
split it - the exponent is nearly constant over a block, so its planes should compress
to almost nothing on their own, and separating them cannot hurt the mantissa.

That reasoning is testable without writing a format. Take a real stream, unpack the
codes, re-pack the three groups separately, compress each, and compare the sum with the
compressed whole. If the split is not smaller, the LZMA pass is already doing the work
and the format stays as it is.

    python3 -m bztx.bitplanes       # -> bztx/results/bitplanes.json
"""
from __future__ import annotations

import json
import lzma
import pathlib

import numpy as np

from bztx.orbital import load
from bztx.twolayer import EBITS, _pack_bits, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
TOLS = (1e-2, 1e-3, 1e-5)
CHANNELS = (("ISS", "X"), ("GOES16", "X"), ("Moon", "X"), ("Voyager1", "X"))


def _codes(blob: bytes):
    import struct
    _, n, block, nblocks, bits, nres, planes, _ = struct.unpack_from("!BQQQiIIB", blob, 4)
    mbits = bits - 1 - EBITS
    width = 1 + EBITS + mbits
    head = 42 + 16 * nblocks + 4
    nbase = (n * width + 7) // 8
    base = blob[head:head + nbase]
    from bztx.twolayer import _unpack_bits
    code = _unpack_bits(base, n, width, bool(planes))
    return code, width, mbits, planes


def split_cost(blob: bytes) -> dict:
    code, width, mbits, planes = _codes(blob)
    z = lambda b: len(lzma.compress(b, preset=6))  # noqa: E731
    whole = z(_pack_bits(code, width, planes))
    side = z(_pack_bits(code & 1, 1, planes))
    expo = z(_pack_bits((code >> 1) & ((1 << EBITS) - 1), EBITS, planes))
    mant = z(_pack_bits(code >> (1 + EBITS), mbits, planes))
    return {"whole": whole, "split": side + expo + mant,
            "side": side, "expo": expo, "mant": mant, "bits": width, "mbits": mbits}


def run():
    res = {"channels": {}}
    for target, chan in CHANNELS:
        x = load(target)[chan]
        for tol in TOLS:
            blob, info = encode_best(x, tol, wrap=lambda b: lzma.compress(b, preset=6))
            cost = split_cost(blob)
            key = f"{target}.{chan}"
            res["channels"].setdefault(key, {})[f"{tol:.0e}"] = {**cost, **info}
            print(f"  {key:<12}{tol:>7.0e}  butun {cost['whole']:>7}  "
                  f"bo'lingan {cost['split']:>7}  (k {cost['expo']:>6}, m {cost['mant']:>7})  "
                  f"{cost['split']/cost['whole']*100-100:+5.1f} %")
    OUT.mkdir(exist_ok=True)
    (OUT / "bitplanes.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    run()

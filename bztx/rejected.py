"""The ideas we rejected, re-measured on data this repository can fetch.

`results/rejected.json` used to have no producer anywhere in the tree, and its anchor
(10.32x at block 1024, bits 9) does not reproduce on any of the 30 channels - it came from
an older slice. The table in `bztx/README.md` section 4 was therefore a number nobody could
regenerate. This module measures the same three questions on a named channel and writes the
answer, so a rejection is a measurement and not a memory.

    python3 -m bztx.rejected        # -> bztx/results/rejected.json

Anchor: ISS.X at a 1 % relative tolerance, LZMA-6 wrapper, the published protocol.
"""
from __future__ import annotations

import json
import lzma
import pathlib

import numpy as np

from bztx.orbital import load
from bztx.twolayer import decode, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
ANCHOR = ("ISS", "X")
TOL = 1e-2
WRAP = lambda b: lzma.compress(b, preset=6)      # noqa: E731 - the shipped wrapper


def _err(x: np.ndarray, blob: bytes) -> float:
    span = float(np.ptp(x)) or 1.0
    rec, _ = decode(blob)
    return float(np.max(np.abs(rec - x))) / span


def run() -> dict:
    x = load(ANCHOR[0])[ANCHOR[1]]
    res: dict = {"anchor": {"object": ANCHOR[0], "channel": ANCHOR[1], "n": int(x.size),
                            "tol": TOL, "protocol": "LZMA-6 wrapper on every stream"}}

    blob, info = encode_best(x, TOL, wrap=WRAP)
    packed = WRAP(blob)            # encode_best sizes candidates with WRAP, it does not apply it
    whole = {"bytes": len(packed), "ratio": x.nbytes / len(packed),
             "block": info["block"], "bits": info["bits"],
             "residual": bool(info["residual"]), "err": _err(x, blob)}
    res["whole"] = whole

    # 1. Local ranges (4 and 8 segments) instead of one block search over the channel.
    segments = {}
    for parts in (2, 4, 8):
        pieces = np.array_split(x, parts)
        total = 0
        worst = 0.0
        for piece in pieces:
            pb, _ = encode_best(piece, TOL, wrap=WRAP)
            total += len(WRAP(pb))
            worst = max(worst, _err(piece, pb))
        segments[str(parts)] = {"bytes": total, "ratio": x.nbytes / total,
                                "vs_whole": (x.nbytes / total) / whole["ratio"],
                                "err": worst}
    res["segments"] = segments

    # 2. A narrower base, searched at that width only. The residual layer is the trap: an
    #    8-bit base is cheap per value and then pays it back in residuals.
    eight = {}
    for bits in (8, 9, 10, 11, 12):
        bb, info_b = encode_best(x, TOL, bits_range=range(bits, bits + 1), wrap=WRAP)
        err = _err(x, bb)
        wb = len(WRAP(bb))
        eight[str(bits)] = {"bytes": wb, "ratio": x.nbytes / wb, "err": err,
                            "block": info_b["block"], "bits": info_b["bits"],
                            "residual": bool(info_b["residual"]),
                            "meets_tolerance": err <= TOL}
    res["eight_bit"] = eight

    OUT.mkdir(exist_ok=True)
    (OUT / "rejected.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    print(f"  whole            {whole['ratio']:6.2f}x  block {whole['block']} bits {whole['bits']}")
    for parts, v in segments.items():
        delta = 100 * (v["vs_whole"] - 1)
        print(f"  {parts} segments      {v['ratio']:6.2f}x  ({delta:+.0f} % vs whole)")
    for bits, v in eight.items():
        mark = "  residual" if v["residual"] else ""
        print(f"  base {int(bits):2d} bits     {v['ratio']:6.2f}x  err {v['err'] * 100:5.2f} %"
              f"  block {v['block']}{mark}")
    return res


if __name__ == "__main__":
    run()

"""The same envelope under three backends, and one container for six channels.

Two questions the paper cannot answer with LZMA-6 alone:

  1. Does the backend matter? `bztx/backends.py` shows zlib-9 beating LZMA-6 on three of
     four channels while running 20x faster, and brotli-11 beating both. The headline
     numbers use LZMA-6, so they are conservative - this measures by how much.
  2. Do the six channels of one object share anything? Today each is its own stream with
     its own header, compressed separately. Concatenating the six blobs and compressing
     once costs nothing and lets the backend see all of them; if that is smaller, the
     container should be per object, not per channel.

    python3 -m bztx.backend_envelope    # -> bztx/results/backend_envelope.json
"""
from __future__ import annotations

import json
import lzma
import pathlib
import statistics as st

import numpy as np

from bztx.orbital import TLES, TARGETS, load
from bztx.twolayer import decode, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
TOLS = (1e-2, 1e-3, 1e-5)
CHANS = ("X", "Y", "Z", "VX", "VY", "VZ")


def wraps():
    out = {"lzma6": lambda b: lzma.compress(b, preset=6),
           "zlib9": lambda b: __import__("zlib").compress(b, 9)}
    try:
        import brotli
        out["brotli11"] = lambda b: brotli.compress(b, quality=11)
    except ImportError:
        pass
    return out


def run():
    names = list(TLES) + list(TARGETS)
    W = wraps()
    res = {"per_backend": {k: {} for k in W}, "multi_channel": {}}
    for name in names:
        chans = load(name)
        for chan in CHANS:
            x = chans[chan]
            for tol in TOLS:
                # one search per (channel, tol): the winning configuration is a property
                # of the data, not of the backend
                blob, info = encode_best(x, tol, wrap=lambda b: lzma.compress(b, preset=6))
                rec, _ = decode(blob)
                err = float(np.max(np.abs(rec - x))) / (float(np.ptp(x)) or 1.0)
                for bname, fn in W.items():
                    ratio = x.nbytes / len(fn(blob))
                    res["per_backend"][bname].setdefault(f"{tol:.0e}", []).append(ratio)
                res["multi_channel"].setdefault(name, {}).setdefault(f"{tol:.0e}", {})[chan] = {
                    "blob": blob, "bytes": int(x.nbytes), "err": err,
                    "bits": info["bits"], "block": info["block"]}
        print(f"  {name} tayyor", flush=True)

    # multi-channel: concatenate the six streams of one object and compress once
    multi = {}
    for name, per_tol in res["multi_channel"].items():
        multi[name] = {}
        for tol, per_chan in per_tol.items():
            raw = sum(v["bytes"] for v in per_chan.values())
            joined = b"".join(per_chan[c]["blob"] for c in CHANS)
            row = {}
            for bname, fn in W.items():
                separate = sum(len(fn(per_chan[c]["blob"])) for c in CHANS)
                together = len(fn(joined))
                row[bname] = {"separate": separate, "together": together,
                              "ratio_separate": raw / separate,
                              "ratio_together": raw / together,
                              "gain": together / separate - 1.0}
            multi[name][tol] = row
    res["multi_channel_summary"] = multi
    for k in res["per_backend"]:
        for tol, vals in res["per_backend"][k].items():
            res["per_backend"][k][tol] = {"median": st.median(vals), "n": len(vals)}
    res.pop("multi_channel")          # the raw blobs are large and not part of the record
    OUT.mkdir(exist_ok=True)
    (OUT / "backend_envelope.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    print("\n  diapazon (30 kanal medianasi):")
    for bname, per_tol in res["per_backend"].items():
        print(f"    {bname:<10} " + "  ".join(f"{t}: {v['median']:6.2f}x" for t, v in per_tol.items()))
    print("\n  ko'p kanalli (6 kanal birga):")
    for name, per_tol in multi.items():
        for tol, row in per_tol.items():
            best = min(row, key=lambda b: row[b]["together"])
            print(f"    {name:<10}{tol}  {best}: {row[best]['ratio_separate']:6.2f}x -> "
                  f"{row[best]['ratio_together']:6.2f}x ({row[best]['gain']*100:+.1f} %)")
    return res


if __name__ == "__main__":
    run()

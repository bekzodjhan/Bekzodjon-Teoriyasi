"""The same envelope under three backends, and one container for six channels.

Two questions the paper cannot answer with LZMA-6 alone:

  1. Does the backend matter? `bztx/backends.py` shows zlib-9 beating LZMA-6 on three of
     four channels while running 20x faster, and brotli-11 beating both. The headline
     numbers use LZMA-6, so they are conservative - this measures by how much.
  2. Do the six channels of one object share anything? Today each is its own stream with
     its own header, compressed separately. Concatenating the six blobs and compressing
     once costs nothing and lets the backend see all of them; if that is smaller, the
     container should be per object, not per channel.

Both questions are answered under a symmetric protocol. The published envelope compares
BZT-2L wrapped in LZMA-6 against raw ZFP output, so every ZFP stream is measured here with
the same wrapper applied (`zfp_symmetric`): a lead that only exists because one codec got
an entropy stage is not a lead of the codec. ZFP is itself an entropy coder, so the
symmetric number is the honest one and the raw number is kept for reference.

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
TOLS = (1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7)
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


def zfp_stream(x, tol: float):
    """ZFP in fixed-accuracy mode at the same relative tolerance, or None without zfpy."""
    try:
        import zfpy
    except ImportError:
        return None
    span = float(np.ptp(x)) or 1.0
    return zfpy.compress_numpy(np.asarray(x, dtype=np.float64), tolerance=tol * span)


def run():
    names = list(TLES) + list(TARGETS)
    W = wraps()
    res = {"per_backend": {k: {} for k in W}, "multi_channel": {}}
    per_channel = []
    zmulti = {}
    for name in names:
        chans = load(name)
        arr = np.stack([chans[c] for c in CHANS])
        norm = arr / np.ptp(arr, axis=1, keepdims=True)
        raw6 = int(sum(chans[c].nbytes for c in CHANS))
        try:
            import zfpy
        except ImportError:
            zfpy = None
        for tol in TOLS:
            z = None if zfpy is None else zfpy.compress_numpy(norm, tolerance=tol)
            zmulti.setdefault(name, {})[f"{tol:.0e}"] = None if z is None else {
                "bytes": len(z), "ratio": raw6 / len(z),
                "post": {bn: len(fn(z)) for bn, fn in W.items()},
                "ratio_post": {bn: raw6 / len(fn(z)) for bn, fn in W.items()}}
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
                zblob = zfp_stream(x, tol)
                per_channel.append({
                    "object": name, "channel": chan, "tol": f"{tol:.0e}",
                    "bytes": int(x.nbytes), "err": err,
                    "bzt": {bn: len(fn(blob)) for bn, fn in W.items()},
                    "zfp": None if zblob is None else {bn: len(fn(zblob)) for bn, fn in W.items()},
                    "zfp_raw": None if zblob is None else len(zblob)})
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
    res["per_channel"] = per_channel
    res["zfp_multi_channel"] = zmulti

    # symmetric protocol: the same backend on both codecs, median over the 30 channels
    sym = {}
    for bname in W:
        for tol in (f"{t:.0e}" for t in TOLS):
            rows = [r for r in per_channel if r["tol"] == tol and r["zfp"]]
            if not rows:
                continue
            bzt_med = st.median(r["bytes"] / r["bzt"][bname] for r in rows)
            zfp_med = st.median(r["bytes"] / r["zfp"][bname] for r in rows)
            raw_med = st.median(r["bytes"] / r["zfp_raw"] for r in rows)
            sym.setdefault(bname, {})[tol] = {
                "bzt": bzt_med, "zfp": zfp_med, "zfp_raw": raw_med,
                "lead": bzt_med / zfp_med, "lead_vs_raw_zfp": bzt_med / raw_med,
                "n": len(rows)}
    res["zfp_symmetric"] = sym

    OUT.mkdir(exist_ok=True)
    (OUT / "backend_envelope.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    print("\n  diapazon (30 kanal medianasi):")
    for bname, per_tol in res["per_backend"].items():
        print(f"    {bname:<10} " + "  ".join(f"{t}: {v['median']:6.2f}x" for t, v in per_tol.items()))
    print("\n  ZFP ham shu backend bilan (simmetrik):")
    for bname, per_tol in sym.items():
        print(f"    {bname:<10} " + "  ".join(
            f"{t}: zfp {v['zfp']:5.2f}x lead {v['lead']:4.2f}x (raw zfp {v['lead_vs_raw_zfp']:4.2f}x)"
            for t, v in per_tol.items()))
    print("\n  ko'p kanalli (6 kanal birga):")
    for name, per_tol in multi.items():
        for tol, row in per_tol.items():
            best = min(row, key=lambda b: row[b]["together"])
            print(f"    {name:<10}{tol}  {best}: {row[best]['ratio_separate']:6.2f}x -> "
                  f"{row[best]['ratio_together']:6.2f}x ({row[best]['gain']*100:+.1f} %)")
    return res


if __name__ == "__main__":
    run()

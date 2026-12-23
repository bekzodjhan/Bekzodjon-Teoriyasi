"""Where the bytes go, section by section, next to ZFP's total.

The two-layer stream has four parts and each is compressed separately here, so the
split is indicative rather than exact: LZMA sees one section at a time instead of the
whole stream, and it cross-references nothing. The totals are exact; the shares are
accurate to roughly a tenth.

    python3 -m bztx.bitacct      # -> bztx/results/bitacct.json
"""
from __future__ import annotations

import json
import lzma
import pathlib
import struct

import numpy as np

from bztx.orbital import load
from bztx.twolayer import EBITS, decode, encode_best

OUT = pathlib.Path(__file__).resolve().parent / "results"
TOLS = (1e-2, 1e-4, 1e-5, 1e-7)
CHANNELS = (("ISS", "X"), ("ISS", "VX"), ("Parker", "X"), ("Moon", "X"), ("Voyager1", "X"))


def _split(blob: bytes) -> dict:
    """Split a v1 stream into header (incl. lo/hi), base planes and the residual tail."""
    (_, n, block, nblocks, bits, nres, planes, _flags) = struct.unpack_from("!BQQQiIIB", blob, 4)
    mbits = bits - 1 - EBITS
    width = 1 + EBITS + mbits
    nbase = (n * width + 7) // 8
    head = 42 + 16 * nblocks + 4
    return {"header": blob[:head], "base": blob[head:head + nbase],
            "residual": blob[head + nbase:], "bits": bits, "nres": nres, "n": n}


def _sizes(sections: dict) -> dict:
    out = {}
    for k, v in sections.items():
        if isinstance(v, bytes):
            out[k] = {"raw": len(v), "lzma": len(lzma.compress(v, preset=6)) if v else 0}
    return out


def run():
    rows = []
    for src, ch in CHANNELS:
        x = load(src)[ch]
        for tol in TOLS:
            blob, info = encode_best(x, tol, wrap=lambda b: lzma.compress(b, preset=6))
            packed = lzma.compress(blob, preset=6)
            sec = _sizes(_split(blob))
            total = sum(s["lzma"] for s in sec.values())
            rec, _ = decode(blob)
            err = float(np.max(np.abs(rec - x)))
            row = {"source": src, "channel": ch, "tol": tol,
                   "ratio": x.nbytes / len(packed), "bytes": len(packed),
                   "err": err, "block": info["block"], "bits": info["bits"],
                   "sections": sec, "sections_sum": total,
                   "share": {k: (v["lzma"] / len(packed) if len(packed) else 0)
                             for k, v in sec.items()}}
            try:
                import zfpy
                zb = zfpy.compress_numpy(x, tolerance=tol * float(np.ptp(x)))
                row["zfp_ratio"] = x.nbytes / len(zb)
            except Exception:                            # noqa: BLE001
                row["zfp_ratio"] = None
            rows.append(row)
            print(f"{src}.{ch:<3}{tol:>8.0e}  {row['ratio']:6.2f}x "
                  f"(zfp {row['zfp_ratio']:5.2f}x)  bits={row['bits']:<3}"
                  f"  baza {row['share']['base']:.0%}  qoldiq {row['share']['residual']:.0%}"
                  f"  sarlavha {row['share']['header']:.0%}")
    OUT.mkdir(exist_ok=True)
    (OUT / "bitacct.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return rows


if __name__ == "__main__":
    run()

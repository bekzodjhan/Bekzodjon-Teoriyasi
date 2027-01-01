#!/usr/bin/env python3
"""BZT-Security: malformed-input and fuzz testing of every decoder in bztx.

Rules: a decoder may raise ValueError, never crash the interpreter, never hang,
never allocate unbounded memory. Every truncated prefix of a valid stream must
be rejected, and every mutated stream must either decode or raise ValueError.

    python3 -m bztx.security     # -> bztx/results/security.json
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np

from bztx.bzt_float import decode_lossless, decode_lossy, encode_lossless, encode_lossy
from bztx.vector import bzt16_decode_block

OUT = pathlib.Path(__file__).resolve().parent / "results"
FIELDS = ("value", "error", "accepted")


def _attempt(fn, blob):
    try:
        fn(blob)
        return "accepted"
    except ValueError as e:
        return f"ValueError: {e}"
    except Exception as e:                               # noqa: BLE001
        return f"UNEXPECTED {type(e).__name__}: {e}"


def run(cases=3000, seed=5):
    rng = np.random.default_rng(seed)
    x = 7000 + 300 * np.sin(np.linspace(0, 30, 4096))
    good_l = encode_lossless(x)
    good_y = encode_lossy(x)
    findings = {"lossless": {"random": [], "truncated": [], "mutated": []},
                "lossy": {"random": [], "truncated": [], "mutated": []}}

    # 1. random bytes
    for _ in range(cases):
        n = int(rng.integers(0, 64))
        blob = bytes(rng.integers(0, 256, n, dtype=np.uint8))
        findings["lossless"]["random"].append(_attempt(decode_lossless, blob))
        findings["lossy"]["random"].append(_attempt(decode_lossy, blob))

    # 2. every truncated prefix of a valid stream
    for cut in range(0, min(len(good_l), 600)):
        findings["lossless"]["truncated"].append(_attempt(decode_lossless, good_l[:cut]))
    for cut in range(0, min(len(good_y), 600)):
        findings["lossy"]["truncated"].append(_attempt(decode_lossy, good_y[:cut]))

    # 3. single-byte mutations
    for _ in range(cases):
        which = "lossless" if rng.random() < 0.5 else "lossy"
        src = good_l if which == "lossless" else good_y
        b = bytearray(src)
        pos = int(rng.integers(0, len(b)))
        b[pos] ^= int(rng.integers(1, 256))
        fn = decode_lossless if which == "lossless" else decode_lossy
        findings[which]["mutated"].append(_attempt(fn, bytes(b)))

    # 4. hostile headers: absurd counts
    hostile = {
        "huge_count_lossless": b"BZFL" + bytes([1]) + (2 ** 63).to_bytes(8, "big"),
        "huge_count_lossy": b"BZFY" + bytes([1]) + (2 ** 63).to_bytes(8, "big") + b"\x00" * 12,
        "zero_block_lossy": b"BZFY" + bytes([1]) + (8).to_bytes(8, "big") + (0).to_bytes(8, "big")
                            + (1).to_bytes(4, "big") + b"\x00" * 16,
        "bad_version": b"BZFL" + bytes([99]) + (0).to_bytes(8, "big"),
    }
    hostile_out = {}
    timings = {}
    for name, blob in hostile.items():
        fn = decode_lossless if "lossless" in name else decode_lossy
        t0 = time.perf_counter()
        # the verdict is the record; the wall-clock number stays in stdout so that
        # results/security.json is byte-identical on every machine
        hostile_out[name] = {"result": _attempt(fn, blob)}
        timings[name] = round((time.perf_counter() - t0) * 1e3, 3)

    # 5. bit-exactness on random bit patterns (NaN payloads, subnormals)
    bits = rng.integers(0, 2 ** 63, 2000, dtype=np.uint64) | np.uint64(0)
    raw = bits.astype(np.uint64).view(np.float64)
    rt = decode_lossless(encode_lossless(raw))
    exact = bool(np.array_equal(rt.view(np.uint64), raw.view(np.uint64)))

    # 6. bzt16 block decoder with hostile codes
    codes = rng.integers(0, 65536, 2048, dtype=np.uint16)
    bzt16_ok = True
    try:
        bzt16_decode_block(codes, lo=-1e9, rng=1e-9)
    except Exception as e:                               # noqa: BLE001
        bzt16_ok = f"{type(e).__name__}: {e}"

    summary = {}
    for which, groups in findings.items():
        counts = {g: {"n": len(v), "accepted": sum(1 for s in v if s == "accepted"),
                      "unexpected": sum(1 for s in v if s.startswith("UNEXPECTED"))}
                  for g, v in groups.items()}
        summary[which] = counts
    res = {"summary": summary, "hostile_headers": hostile_out,
           "random_bits_bit_exact": exact,
           "bzt16_hostile_codes": bzt16_ok,
           "samples": {w: {g: v[:20] for g, v in grp.items()} for w, grp in findings.items()}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "security.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("hostile:", json.dumps(hostile_out, indent=1))
    print("hostile timings (ms):", timings)
    print("random bit patterns bit-exact:", exact, "| bzt16 hostile:", bzt16_ok)
    return res


if __name__ == "__main__":
    run()

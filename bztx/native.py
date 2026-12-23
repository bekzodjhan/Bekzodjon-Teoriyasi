"""ctypes wrapper for the BZT-2L C kernel.

The Python implementation in `bztx.twolayer` stays the reference. This wrapper
builds `bztx/native/libbzt2l.so` on first use (needs a C compiler) and exposes
`encode` / `decode` with the same signature, so the two can be compared byte for
byte.

    python3 -m bztx.native --bench      # speed of C vs Python
"""
from __future__ import annotations

import ctypes
import pathlib
import shutil
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent / "native"
SRC = HERE / "bzt2l.c"
LIB = HERE / "libbzt2l.so"


def build(force: bool = False) -> pathlib.Path:
    if LIB.exists() and not force and LIB.stat().st_mtime >= SRC.stat().st_mtime:
        return LIB
    cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    if not cc:
        raise RuntimeError("no C compiler found")
    HERE.mkdir(parents=True, exist_ok=True)
    # -ffp-contract=off: without it GCC fuses u*rng+lo into an FMA and the decoded
    # values differ from the NumPy reference in the last bit.
    cmd = [cc, "-O3", "-march=native", "-ffp-contract=off", "-fno-fast-math",
           "-fexcess-precision=standard", "-shared", "-fPIC", "-o", str(LIB), str(SRC), "-lm"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"build failed: {r.stderr}")
    return LIB


_lib = None


def lib():
    global _lib
    if _lib is None:
        _lib = ctypes.CDLL(str(build()))
        _lib.bzt2l_encode.restype = ctypes.c_long
        _lib.bzt2l_encode.argtypes = [
            ctypes.POINTER(ctypes.c_double), ctypes.c_long, ctypes.c_int, ctypes.c_long,
            ctypes.c_int, ctypes.c_int, ctypes.c_double,
            ctypes.POINTER(ctypes.c_uint8), ctypes.c_long]
        _lib.bzt2l_decode.restype = ctypes.c_long
        _lib.bzt2l_decode.argtypes = [
            ctypes.POINTER(ctypes.c_uint8), ctypes.c_long,
            ctypes.POINTER(ctypes.c_double), ctypes.c_long]
    return _lib


def encode(x, bits=14, block=1024, planes=True, residual=True, rel_tol=1e-4) -> bytes:
    x = np.ascontiguousarray(np.asarray(x, dtype=np.float64).ravel())
    if not np.all(np.isfinite(x)):
        raise ValueError("BZT-2L needs finite values")
    cap = int(x.size) * 8 + 1 << 20
    buf = np.empty(cap, dtype=np.uint8)
    n = lib().bzt2l_encode(x.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
                           x.size, bits, block, int(planes), int(residual), rel_tol,
                           buf.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)), cap)
    if n < 0:
        raise ValueError(f"native encode failed: {n}")
    return bytes(buf[:n])


def decode(blob: bytes):
    blob = bytes(blob)
    n = int.from_bytes(blob[5:13], "big")
    out = np.empty(n, dtype=np.float64)
    got = lib().bzt2l_decode((ctypes.c_uint8 * len(blob)).from_buffer_copy(blob), len(blob),
                             out.ctypes.data_as(ctypes.POINTER(ctypes.c_double)), n)
    if got < 0:
        raise ValueError(f"native decode failed: {got}")
    return out, {"bytes": len(blob), "bits": int.from_bytes(blob[29:33], "big")}


def bench(n=1_000_000, bits=14, block=1024):
    import time

    from bztx.twolayer import decode as py_decode
    from bztx.twolayer import encode as py_encode

    x = 7000 + 300 * np.sin(np.linspace(0, 40, n)) + 5 * np.sin(np.linspace(0, 900, n))
    row = {}

    t0 = time.perf_counter(); pyb = py_encode(x, bits=bits, block=block); t1 = time.perf_counter()
    py_decode(pyb); t2 = time.perf_counter()
    row["python"] = {"enc_mb_s": n * 8 / 1e6 / (t1 - t0), "dec_mb_s": n * 8 / 1e6 / (t2 - t1),
                     "ratio": x.nbytes / len(pyb)}

    t0 = time.perf_counter(); cb = encode(x, bits=bits, block=block); t1 = time.perf_counter()
    decode(cb); t2 = time.perf_counter()
    row["c"] = {"enc_mb_s": n * 8 / 1e6 / (t1 - t0), "dec_mb_s": n * 8 / 1e6 / (t2 - t1),
                "ratio": x.nbytes / len(cb)}
    row["identical_bytes"] = pyb == cb
    row["bytes_python"] = len(pyb)
    row["bytes_c"] = len(cb)

    try:
        import zfpy
        t0 = time.perf_counter()
        zb = zfpy.compress_numpy(x, tolerance=1e-3)
        t1 = time.perf_counter()
        zfpy.decompress_numpy(zb)
        t2 = time.perf_counter()
        row["zfp"] = {"enc_mb_s": n * 8 / 1e6 / (t1 - t0), "dec_mb_s": n * 8 / 1e6 / (t2 - t1),
                      "ratio": x.nbytes / len(zb)}
    except Exception:                                    # noqa: BLE001
        row["zfp"] = None

    print(f"{'impl':<8}{'enc MB/s':>10}{'dec MB/s':>10}{'ratio':>8}")
    for k in ("python", "c", "zfp"):
        v = row.get(k)
        if v:
            print(f"{k:<8}{v['enc_mb_s']:>10.1f}{v['dec_mb_s']:>10.1f}{v['ratio']:>8.2f}")
    print("byte-identical:", row["identical_bytes"],
          f"({row['bytes_python']} vs {row['bytes_c']} bytes)")
    return row


if __name__ == "__main__":
    if "--build-only" in sys.argv:
        print(build())
    else:
        bench()


def bench_matched(n=1_000_000, target=1e-3, profile="telemetry"):
    """BZT-2L (C kernel) against ZFP at the same target error, speed included.

    The BZT configuration is chosen as the smallest blob that meets the target
    (raw, +zstd, +lzma), which is what a user would ship.
    """
    import lzma
    import time

    import zstandard as zstd

    if profile == "telemetry":
        x = 7000 + 300 * np.sin(np.linspace(0, 40, n)) + 5 * np.sin(np.linspace(0, 900, n))
    elif profile == "counter":
        x = np.floor(np.linspace(0, 1e6, n))
    else:
        rng = np.random.default_rng(0)
        x = rng.standard_normal(n)
    span = float(np.ptp(x)) or 1.0
    mb = n * 8 / 1e6
    out = {"n": n, "profile": profile, "target": target, "candidates": []}

    best = None
    for bits in range(9, 21):
        for residual in (False, True):
            t0 = time.perf_counter()
            blob = encode(x, bits=bits, residual=residual, rel_tol=target)
            t_enc = time.perf_counter() - t0
            t0 = time.perf_counter()
            rec, _ = decode(blob)
            t_dec = time.perf_counter() - t0
            err = float(np.max(np.abs(rec - x))) / span
            if err > target * 1.0000001:
                continue
            variants = {"raw": len(blob)}
            for name, fn in (("zstd", lambda b: zstd.ZstdCompressor(level=3).compress(b)),
                             ("lzma", lambda b: lzma.compress(b, preset=6))):
                t0 = time.perf_counter()
                c = fn(blob)
                te = time.perf_counter() - t0
                t0 = time.perf_counter()
                fn and None
                variants[name] = {"bytes": len(c), "enc_s": te}
            cand = {"bits": bits, "residual": residual, "rel_err": err, "raw": len(blob),
                    "enc_mb_s": mb / t_enc, "dec_mb_s": mb / t_dec,
                    "variants": variants}
            out["candidates"].append(cand)
            for name in ("raw", "zstd", "lzma"):
                size = variants[name] if name == "raw" else variants[name]["bytes"]
                if best is None or size < best[0]:
                    best = (size, cand, name)

    if best:
        size, cand, name = best
        enc = cand["enc_mb_s"] if name == "raw" else 1.0 / (
            1.0 / cand["enc_mb_s"] + cand["variants"][name]["enc_s"] / (n * 8 / 1e6) / 1.0)
        out["bzt2l"] = {"wrap": name, "ratio": x.nbytes / size, "bytes": size,
                        "bits": cand["bits"], "residual": cand["residual"],
                        "enc_mb_s": cand["enc_mb_s"],
                        "enc_mb_s_end_to_end": (n * 8 / 1e6) / (
                            (n * 8 / 1e6) / cand["enc_mb_s"] + cand["variants"][name]["enc_s"])
                        if name != "raw" else cand["enc_mb_s"],
                        "dec_mb_s": cand["dec_mb_s"], "rel_err": cand["rel_err"]}

    try:
        import zfpy
        t0 = time.perf_counter()
        zb = zfpy.compress_numpy(x, tolerance=target * span)
        t1 = time.perf_counter()
        zfpy.decompress_numpy(zb)
        t2 = time.perf_counter()
        out["zfp"] = {"ratio": x.nbytes / len(zb), "enc_mb_s": mb / (t1 - t0),
                      "dec_mb_s": mb / (t2 - t1), "tol": target * span}
    except Exception:                                     # noqa: BLE001
        out["zfp"] = None
    return out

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
    base = [cc, "-O3", "-march=native", "-ffp-contract=off", "-fno-fast-math",
            "-fexcess-precision=standard", "-shared", "-fPIC", "-o", str(LIB), str(SRC), "-lm"]
    r = subprocess.run(base[:1] + ["-fopenmp"] + base[1:], capture_output=True, text=True)
    if r.returncode != 0:                       # no OpenMP on this toolchain
        r = subprocess.run(base, capture_output=True, text=True)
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
        _lib.bzt2l_threads.restype = ctypes.c_int
        _lib.bzt2l_threads.argtypes = [ctypes.c_int]
        _lib.bzt2l_max_threads.restype = ctypes.c_int
    return _lib


def set_threads(n: int = 0) -> int:
    """0 keeps the OpenMP default; 1 forces the serial path."""
    return int(lib().bzt2l_threads(int(n)))


def max_threads() -> int:
    return int(lib().bzt2l_max_threads())


def encode(x, bits=14, block=1024, planes=True, residual=True, rel_tol=1e-4) -> bytes:
    x = np.ascontiguousarray(np.asarray(x, dtype=np.float64).ravel())
    if not np.all(np.isfinite(x)):
        raise ValueError("BZT-2L needs finite values")
    cap = int(x.size) * 8 + (1 << 20)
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

    t0 = time.perf_counter()
    pyb = py_encode(x, bits=bits, block=block)
    t1 = time.perf_counter()
    py_decode(pyb)
    t2 = time.perf_counter()
    row["python"] = {"enc_mb_s": n * 8 / 1e6 / (t1 - t0), "dec_mb_s": n * 8 / 1e6 / (t2 - t1),
                     "ratio": x.nbytes / len(pyb)}

    set_threads(1)
    t0 = time.perf_counter()
    cb = encode(x, bits=bits, block=block)
    t1 = time.perf_counter()
    decode(cb)
    t2 = time.perf_counter()
    row["c_1t"] = {"enc_mb_s": n * 8 / 1e6 / (t1 - t0), "dec_mb_s": n * 8 / 1e6 / (t2 - t1),
                   "ratio": x.nbytes / len(cb)}
    nt = max_threads()
    set_threads(0)
    t0 = time.perf_counter()
    cb2 = encode(x, bits=bits, block=block)
    t1 = time.perf_counter()
    decode(cb2)
    t2 = time.perf_counter()
    row["c_mt"] = {"threads": nt, "enc_mb_s": n * 8 / 1e6 / (t1 - t0),
                   "dec_mb_s": n * 8 / 1e6 / (t2 - t1),
                   "ratio": x.nbytes / len(cb2), "identical_to_serial": cb == cb2}
    row["c"] = row["c_mt"]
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
    for k in ("python", "c_1t", "c_mt", "zfp"):
        v = row.get(k)
        if v:
            print(f"{k:<8}{v['enc_mb_s']:>10.1f}{v['dec_mb_s']:>10.1f}{v['ratio']:>8.2f}")
    print(f"threads={row['c_mt']['threads']}  serial==threaded: "
          f"{row['c_mt']['identical_to_serial']}")
    print("byte-identical to Python:", row["identical_bytes"],
          f"({row['bytes_python']} vs {row['bytes_c']} bytes)")
    return row


if __name__ == "__main__":
    if "--build-only" in sys.argv:
        print(build())
    else:
        bench()


def bench_matched(n=1_000_000, target=1e-3, profile="telemetry"):
    """BZT-2L (both shipping modes) against ZFP at the same target error."""
    import time

    r = bench_wrappers(n=n, target=target, profile=profile)
    x = None
    if profile == "telemetry":
        x = 7000 + 300 * np.sin(np.linspace(0, 40, n)) + 5 * np.sin(np.linspace(0, 900, n))
    elif profile == "counter":
        x = np.floor(np.linspace(0, 1e6, n))
    else:
        x = np.random.default_rng(0).standard_normal(n)
    span = float(np.ptp(x)) or 1.0
    mb = n * 8 / 1e6
    by_wrap = {row["wrap"]: row for row in r["rows"]}
    out = {"profile": profile, "n": n, "target": target, "bits": r["bits"],
           "residual": r["residual"],
           "kernel": {"enc_mb_s": r["kernel_enc_mb_s"], "dec_mb_s": r["kernel_dec_mb_s"],
                      "threads": max_threads()},
           "fast": by_wrap["zstd-3"], "ratio_mode": by_wrap["lzma-6"]}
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


def bench_wrappers(n=1_000_000, target=1e-3, profile="telemetry"):
    """Ratio and END-TO-END speed (kernel + wrapper) for every wrapper.

    Speeds are always quoted over the original float64 bytes, so a wrapper that is
    faster than the kernel cannot inflate the number: enc = kernel + compress.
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

    best = None
    for bits in range(9, 21):
        for residual in (False, True):
            t0 = time.perf_counter()
            blob = encode(x, bits=bits, residual=residual, rel_tol=target)
            t_enc = time.perf_counter() - t0
            t0 = time.perf_counter()
            rec, _ = decode(blob)
            t_dec = time.perf_counter() - t0
            if float(np.max(np.abs(rec - x))) / span > target * 1.0000001:
                continue
            if best is None or len(blob) < len(best[0]):
                best = (blob, bits, residual, t_enc, t_dec)
    blob, bits, residual, t_enc, t_dec = best

    zdec = lambda b: zstd.ZstdDecompressor().decompress(b, max_output_size=len(blob) * 64)  # noqa: E731
    wrappers = {
        "none": (lambda b: b, lambda b: b),
        "zstd-1": (lambda b: zstd.ZstdCompressor(level=1).compress(b), zdec),
        "zstd-3": (lambda b: zstd.ZstdCompressor(level=3).compress(b), zdec),
        "zstd-9": (lambda b: zstd.ZstdCompressor(level=9).compress(b), zdec),
        "lzma-6": (lambda b: lzma.compress(b, preset=6), lambda b: lzma.decompress(b)),
    }
    rows = []
    for name, (comp, dec) in wrappers.items():
        t0 = time.perf_counter()
        c = comp(blob)
        t_c = time.perf_counter() - t0
        t0 = time.perf_counter()
        dec(c)
        t_d = time.perf_counter() - t0
        rows.append({"wrap": name, "bytes": len(c), "ratio": x.nbytes / len(c),
                     "enc_mb_s": mb / (t_enc + t_c), "dec_mb_s": mb / (t_d + t_dec)})
    return {"profile": profile, "n": n, "target": target, "bits": bits,
            "residual": residual, "raw_bytes": len(blob),
            "kernel_enc_mb_s": mb / t_enc, "kernel_dec_mb_s": mb / t_dec,
            "rows": rows}


if __name__ == "__main__" and "--wrappers" in sys.argv:
    import json

    out = [bench_wrappers(profile=p) for p in ("telemetry", "counter", "random")]
    RESULTS = pathlib.Path(__file__).resolve().parent / "results"
    RESULTS.mkdir(exist_ok=True)
    # The name says what it holds: wrapper timings, not the C-vs-Python byte identity.
    # `results/native.json` was a hand-run artifact of a schema no module emits; it is gone.
    (RESULTS / "native_wrappers.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))

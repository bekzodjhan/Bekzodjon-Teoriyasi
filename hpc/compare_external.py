"""Tashqi kodeklar bilan solishtirish: zstd, lz4, gzip.

    python3 compare_external.py --dir /tmp/raw --reps 3

Har `.bin` fayl — uint32 massiv (4 bayt/qiymat, little-endian).
Chiqish: dataset,codec,bayt,bayt/qiymat,enc_MB_s,dec_MB_s,exact
"""
from __future__ import annotations

import argparse
import glob
import gzip
import os
import statistics
import sys
import time

import lz4.frame
import zstandard as zstd


def timed(fn, data, reps):
    times = []
    out = None
    for _ in range(reps):
        t = time.perf_counter()
        out = fn(data)
        times.append(time.perf_counter() - t)
    return statistics.median(times), out


def codecs():
    return [
        ("zstd-3", lambda d: zstd.ZstdCompressor(level=3).compress(d),
         zstd.ZstdDecompressor().decompress),
        ("zstd-19", lambda d: zstd.ZstdCompressor(level=19).compress(d),
         zstd.ZstdDecompressor().decompress),
        ("lz4", lz4.frame.compress, lz4.frame.decompress),
        ("gzip-6", lambda d: gzip.compress(d, 6), gzip.decompress),
    ]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="/tmp/raw")
    ap.add_argument("--reps", type=int, default=3)
    a = ap.parse_args()

    files = sorted(glob.glob(os.path.join(a.dir, "*.bin")))
    if not files:
        print(f"fayl yo'q: {a.dir}/*.bin", file=sys.stderr)
        return 2

    print("dataset,codec,bayt,bayt_qiymat,enc_MB_s,dec_MB_s,exact")
    for path in files:
        name = os.path.basename(path)[:-4]
        raw = open(path, "rb").read()
        n = len(raw) // 4
        if n == 0:
            continue
        mb = len(raw) / 1e6
        for cname, enc, dec in codecs():
            te, blob = timed(enc, raw, a.reps)
            td, back = timed(dec, blob, a.reps)
            exact = "yes" if back == raw else "no"
            print(f"{name},{cname},{len(blob)},{len(blob) / n:.2f},"
                  f"{mb / te:.1f},{mb / td:.1f},{exact}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

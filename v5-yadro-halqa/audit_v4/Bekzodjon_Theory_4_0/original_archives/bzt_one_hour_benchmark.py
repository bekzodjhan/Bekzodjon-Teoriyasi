#!/usr/bin/env python3
"""
BZT-30 benchmark — reproducible one-hour stress test.

Compares:
  A) conventional 32-bit unsigned integer storage
  B) BZT 30-bit offset packing

The tested range is:
  10,000,000,000 .. 10,999,999,999

IMPORTANT:
- BZT-30 is an exact fixed-range encoding proposal, not a general-purpose
  compression algorithm.
- This benchmark measures Python implementations. It does not establish
  native CPU/GPU performance.
- Default duration is 3600 seconds (one hour).
"""

import argparse
import random
import struct
import time
import hashlib
import platform
import sys

BASE = 10_000_000_000
RANGE = 1_000_000_000
BITS = 30
MASK = (1 << BITS) - 1

def bzt_pack(values):
    acc = 0
    bit_count = 0
    out = bytearray()
    for number in values:
        value = number - BASE
        if not 0 <= value < RANGE:
            raise ValueError("number outside BZT demo range")
        acc = (acc << BITS) | value
        bit_count += BITS
        while bit_count >= 8:
            bit_count -= 8
            out.append((acc >> bit_count) & 0xFF)
            acc &= (1 << bit_count) - 1 if bit_count else 0
    if bit_count:
        out.append((acc << (8 - bit_count)) & 0xFF)
    return bytes(out)

def bzt_unpack(data, count):
    acc = 0
    bit_count = 0
    pos = 0
    result = []
    for _ in range(count):
        while bit_count < BITS:
            acc = (acc << 8) | data[pos]
            pos += 1
            bit_count += 8
        bit_count -= BITS
        value = (acc >> bit_count) & MASK
        acc &= (1 << bit_count) - 1 if bit_count else 0
        result.append(BASE + value)
    return result

def baseline_pack(values):
    offsets = [v - BASE for v in values]
    return struct.pack(">" + str(len(offsets)) + "I", *offsets)

def baseline_unpack(data, count):
    offsets = struct.unpack(">" + str(count) + "I", data)
    return [BASE + v for v in offsets]

def run_case(name, values):
    expected = values

    t0 = time.perf_counter()
    if name == "BZT-30":
        packed = bzt_pack(values)
    else:
        packed = baseline_pack(values)
    encode_s = time.perf_counter() - t0

    t0 = time.perf_counter()
    if name == "BZT-30":
        restored = bzt_unpack(packed, len(values))
    else:
        restored = baseline_unpack(packed, len(values))
    decode_s = time.perf_counter() - t0

    if restored != expected:
        raise AssertionError(name + " failed exact round-trip")

    return {
        "bytes": len(packed),
        "encode_s": encode_s,
        "decode_s": decode_s,
        "items": len(values),
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=int, default=3600,
                        help="test duration; default 3600 (one hour)")
    parser.add_argument("--batch", type=int, default=20000,
                        help="numbers per test batch")
    parser.add_argument("--seed", type=int, default=20261221)
    args = parser.parse_args()

    if args.seconds <= 0 or args.batch <= 0:
        parser.error("--seconds and --batch must be positive")

    rng = random.Random(args.seed)
    start = time.perf_counter()
    end = start + args.seconds
    totals = {
        "BZT-30": {"bytes": 0, "encode_s": 0.0, "decode_s": 0.0, "items": 0},
        "UINT32": {"bytes": 0, "encode_s": 0.0, "decode_s": 0.0, "items": 0},
    }
    rounds = 0

    print("BZT-30 ONE-HOUR BENCHMARK")
    print("Python:", sys.version.split()[0], "| Platform:", platform.platform())
    print("Duration:", args.seconds, "seconds | Batch:", args.batch)
    print("Workload: deterministic-seed random integers in the BZT range")
    print("Correctness: exact round-trip required for every batch")
    print("-" * 72)

    while time.perf_counter() < end:
        values = [BASE + rng.randrange(RANGE) for _ in range(args.batch)]

        # Run both encoders on exactly the same input batch.
        for name in ("UINT32", "BZT-30"):
            result = run_case(name, values)
            for key in totals[name]:
                totals[name][key] += result[key]

        rounds += 1
        if rounds % 10 == 0:
            elapsed = time.perf_counter() - start
            print(f"progress: {elapsed:.1f}s / {args.seconds}s; "
                  f"batches={rounds}", flush=True)

    elapsed = time.perf_counter() - start
    print("\nFINAL RESULTS")
    print("Elapsed seconds:", round(elapsed, 3))
    print("Batches:", rounds)
    for name in ("UINT32", "BZT-30"):
        t = totals[name]
        enc_rate = t["items"] / t["encode_s"] if t["encode_s"] else 0
        dec_rate = t["items"] / t["decode_s"] if t["decode_s"] else 0
        print(f"\n{name}")
        print("  total values:", t["items"])
        print("  total encoded bytes:", t["bytes"])
        print("  encode values/sec:", round(enc_rate, 1))
        print("  decode values/sec:", round(dec_rate, 1))
        print("  encode seconds:", round(t["encode_s"], 3))
        print("  decode seconds:", round(t["decode_s"], 3))

    b = totals["UINT32"]["bytes"]
    z = totals["BZT-30"]["bytes"]
    print("\nSIZE REDUCTION vs UINT32:", round((1 - z / b) * 100, 2), "%")
    print("All batches passed exact round-trip validation.")
    print("Note: compare results on the same machine and Python version.")

if __name__ == "__main__":
    main()

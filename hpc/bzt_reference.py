"""BZT-30 reference implementation + property tests.

This is the normative definition of the byte format used by bzt_hpc.cpp:

    value j (0-based) occupies bits [30*j, 30*j + 30) of the stream.
    Bit b of the stream is bit (b % 8) of byte (b // 8), i.e. LSB-first
    inside every byte (little-endian bit order).

Any implementation that produces different bytes is incompatible.
"""
from __future__ import annotations

import argparse
import os
import random
import struct

BASE = 10_000_000_000
MAX_OFFSET = 999_999_999
BITS = 30
MASK = (1 << BITS) - 1
BYTES = 5  # 30 bits span at most 5 bytes at any bit offset


def encode_number(n: int) -> int:
    if not BASE <= n <= BASE + MAX_OFFSET:
        raise ValueError(f"{n} outside BZT-30 domain")
    return n - BASE


def decode_offset(k: int) -> int:
    if not 0 <= k <= MAX_OFFSET:
        raise ValueError(f"offset {k} outside BZT-30 domain")
    return k + BASE


def pack30(values) -> bytes:
    out = bytearray((len(values) * BITS + 7) // 8)
    for j, value in enumerate(values):
        if not 0 <= value <= MAX_OFFSET:
            raise ValueError(f"offset {value} outside BZT-30 domain")
        bitpos = j * BITS
        byte = bitpos >> 3
        shift = bitpos & 7
        word = value << shift
        for b in range(BYTES):
            idx = byte + b
            if idx < len(out):
                out[idx] |= (word >> (8 * b)) & 0xFF
    return bytes(out)


def unpack30(data: bytes, count: int) -> list[int]:
    expected = (count * BITS + 7) // 8
    if len(data) != expected:
        raise ValueError(f"wrong buffer length: expected {expected}, got {len(data)}")
    values = []
    for j in range(count):
        bitpos = j * BITS
        byte = bitpos >> 3
        shift = bitpos & 7
        word = 0
        for b in range(BYTES):
            idx = byte + b
            if idx < len(data):
                word |= data[idx] << (8 * b)
        values.append((word >> shift) & MASK)
    return values


def pack_delta(values) -> bytes:
    out = bytearray()
    prev = 0
    for value in values:
        d = value - prev
        prev = value
        z = (d << 1) ^ (d >> 63)
        while z >= 0x80:
            out.append((z & 0x7F) | 0x80)
            z >>= 7
        out.append(z)
    return bytes(out)


def unpack_delta(data: bytes, count: int) -> list[int]:
    out = []
    pos = 0
    prev = 0
    for _ in range(count):
        z = 0
        shift = 0
        while True:
            b = data[pos]
            pos += 1
            z |= (b & 0x7F) << shift
            if not b & 0x80:
                break
            shift += 7
        prev += (z >> 1) ^ -(z & 1)
        out.append(prev)
    return out


def glyph_rows(value: int) -> list[str]:
    """5x6 visualization of 30 bits. Display only; no extra compression."""
    if not 0 <= value < (1 << BITS):
        raise ValueError("value must fit in 30 bits")
    s = format(value, "030b")
    return [s[i:i + 6] for i in range(0, 30, 6)]


# ── tests ───────────────────────────────────────────────────────────────
def test_domain() -> None:
    assert encode_number(BASE) == 0
    assert encode_number(BASE + MAX_OFFSET) == MAX_OFFSET
    assert decode_offset(0) == BASE
    assert decode_offset(MAX_OFFSET) == BASE + MAX_OFFSET
    for bad in (BASE - 1, BASE + MAX_OFFSET + 1, -1):
        try:
            encode_number(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"domain check missed {bad}")
    for bad in (-1, MAX_OFFSET + 1):
        try:
            decode_offset(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"offset check missed {bad}")


def test_boundaries() -> None:
    values = [0, 1, 2, 63, 64, 65, MAX_OFFSET - 1, MAX_OFFSET]
    blob = pack30(values)
    assert len(blob) == (len(values) * BITS + 7) // 8
    assert unpack30(blob, len(values)) == values


def test_single_bit_patterns() -> None:
    for bit in range(BITS):
        v = 1 << bit
        assert unpack30(pack30([v]), 1) == [v]


def test_random_property() -> None:
    rnd = random.Random(1234)
    for n in (0, 1, 2, 7, 8, 9, 15, 16, 17, 63, 64, 1000):
        values = [rnd.randrange(MAX_OFFSET + 1) for _ in range(n)]
        assert unpack30(pack30(values), n) == values


def test_delta_roundtrip() -> None:
    rnd = random.Random(99)
    for values in (
        [0] * 10,
        list(range(1000)),
        [rnd.randrange(MAX_OFFSET + 1) for _ in range(1000)],
    ):
        assert unpack_delta(pack_delta(values), len(values)) == values


def test_glyph() -> None:
    rows = glyph_rows(123456789)
    assert len(rows) == 5 and all(len(r) == 6 for r in rows)
    assert int("".join(rows), 2) == 123456789


def run_all() -> None:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
    print(f"BZT-30 reference: {len(tests)} test groups PASS")


def check_dump(dump_dir: str) -> None:
    """Verify that the C++ dump matches this reference byte-for-byte."""
    with open(os.path.join(dump_dir, "input.bin"), "rb") as f:
        raw = f.read()
    n = len(raw) // 4
    values = list(struct.unpack(f"<{n}I", raw))
    with open(os.path.join(dump_dir, "packed.bin"), "rb") as f:
        packed = f.read()
    with open(os.path.join(dump_dir, "unpacked.bin"), "rb") as f:
        unpacked = f.read()

    expected = pack30(values)
    assert packed == expected, (
        f"packed bytes differ: C++ {len(packed)} B, reference {len(expected)} B"
    )
    assert unpack30(packed, n) == values
    assert list(struct.unpack(f"<{n}I", unpacked)) == values
    assert unpack_delta(pack_delta(values), n) == values
    print(f"cross-check: {n} values, {len(packed)} bytes, byte-exact PASS")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-dump", metavar="DIR")
    args = ap.parse_args()
    run_all()
    if args.check_dump:
        check_dump(args.check_dump)


if __name__ == "__main__":
    main()

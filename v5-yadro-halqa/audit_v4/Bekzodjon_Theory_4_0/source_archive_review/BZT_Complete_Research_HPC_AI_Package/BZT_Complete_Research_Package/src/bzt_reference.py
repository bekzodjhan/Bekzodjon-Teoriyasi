#!/usr/bin/env python3
"""BZT-30 correctness reference. Not an optimized benchmark."""
BASE = 10_000_000_000
MAX_OFFSET = 999_999_999
BITS = 30
MASK = (1 << BITS) - 1

def encode_number(n: int) -> int:
    if not BASE <= n <= BASE + MAX_OFFSET:
        raise ValueError("number outside BZT-30 domain")
    return n - BASE

def decode_offset(k: int) -> int:
    if not 0 <= k <= MAX_OFFSET:
        raise ValueError("offset outside BZT-30 domain")
    return k + BASE

def pack30(values):
    """Pack offsets as a little-endian bitstream; returns bytes."""
    out = bytearray((len(values) * BITS + 7) // 8)
    bitpos = 0
    for value in values:
        if not 0 <= value <= MAX_OFFSET:
            raise ValueError("offset outside BZT-30 domain")
        bytepos = bitpos >> 3
        shift = bitpos & 7
        word = value << shift
        for j in range(5):  # 30 bits span at most 5 bytes
            idx = bytepos + j
            if idx < len(out):
                out[idx] |= (word >> (8 * j)) & 0xFF
        bitpos += BITS
    return bytes(out)

def unpack30(data: bytes, count: int):
    expected = (count * BITS + 7) // 8
    if len(data) != expected:
        raise ValueError(f"wrong buffer length: expected {expected}, got {len(data)}")
    values = []
    bitpos = 0
    for _ in range(count):
        bytepos = bitpos >> 3
        shift = bitpos & 7
        word = 0
        for j in range(5):
            idx = bytepos + j
            if idx < len(data):
                word |= data[idx] << (8 * j)
        values.append((word >> shift) & MASK)
        bitpos += BITS
    return values

def glyph_rows(value: int):
    """Return 5 strings of 6 bits: visualization only, not extra compression."""
    if not 0 <= value < (1 << 30):
        raise ValueError("value must fit in 30 bits")
    s = format(value, "030b")
    return [s[i:i+6] for i in range(0, 30, 6)]

def self_test():
    samples = [0, 1, 2, 63, 64, 65, MAX_OFFSET, 123456789]
    packed = pack30(samples)
    assert unpack30(packed, len(samples)) == samples
    numbers = [BASE + x for x in samples]
    assert [decode_offset(encode_number(n)) for n in numbers] == numbers
    assert len(glyph_rows(MAX_OFFSET)) == 5
    print("BZT-30 reference tests: PASS")
    print("Sample glyph for 123456789:")
    print("\n".join(glyph_rows(123456789)))

if __name__ == "__main__":
    self_test()

"""BZT-R32: yadro va halqa codec for x in [0, 1).

The 32-bit word is the float32 layout with the sign bit re-used as the "side"
flag:

    side = 0  ->  x = dist          (x <= 0.5, nearest boundary is 0)
    side = 1  ->  x = 1 - dist      (x >  0.5, nearest boundary is 1)

`dist` is the distance to the nearest integer boundary and is stored with the
same 23-bit mantissa float32 would use. Relative resolution on `dist` is
therefore 2**-24 for every dist in (0, 0.5], while float32 loses precision on
`dist` in proportion to 1/dist.
"""

import struct

SIGN_BIT = 1 << 31
LOW_MASK = SIGN_BIT - 1
MANT_BITS = 23
EXP_BIAS = 127
# Largest raw pattern a positive float32 <= 0.5 can have (0.5 == 0x3F000000).
HALF_RAW = 0x3F000000
KEY_TOP = 2 * HALF_RAW


def f32_bits(value):
    """Raw IEEE-754 binary32 pattern of a finite non-negative float."""
    return struct.unpack("<I", struct.pack("<f", value))[0]


def bits_f32(bits):
    return struct.unpack("<f", struct.pack("<I", bits & 0xFFFFFFFF))[0]


def encode(x):
    """Map x in [0, 1) to a 32-bit code."""
    if not (0.0 <= x < 1.0):
        raise ValueError("BZT-R32 domain is [0, 1)")
    side = 0 if x <= 0.5 else 1
    dist = x if side == 0 else 1.0 - x
    return (side << 31) | (f32_bits(dist) & LOW_MASK)


def decode(code):
    """Map a 32-bit code back to x in [0, 1)."""
    code &= 0xFFFFFFFF
    dist = bits_f32(code & LOW_MASK)
    return dist if not (code & SIGN_BIT) else 1.0 - dist


def split(x):
    """Return (side, dist) for x in [0, 1)."""
    if not (0.0 <= x < 1.0):
        raise ValueError("BZT-R32 domain is [0, 1)")
    return (0, x) if x <= 0.5 else (1, 1.0 - x)


def order_key(x):
    """Strictly increasing integer key on [0, 1].

    side 0: key = raw(dist)               -> [0, 0x3F000000]
    side 1: key = 0x7E000000 - raw(dist)  -> [0x3F000000, 0x7E000000]
    The two branches meet exactly at x = 0.5, so the key is monotone.
    """
    side, dist = split(x)
    raw = f32_bits(dist) & LOW_MASK
    return raw if side == 0 else KEY_TOP - raw


SCALE64 = 1 << 64


def order_key64(x):
    """64-bit order key built from (side, dist), never from 1 - dist.

    Because the key is assembled from the residual, it keeps full 2**-64
    resolution on d even when x itself sits too close to 1 for binary64.
    """
    side, dist = split(x)
    num, den = float(dist).as_integer_ratio()
    q = (num << 64) // den
    return q if side == 0 else SCALE64 - q


def key_from_pair(side, dist):
    """64-bit order key assembled from (side, dist) alone."""
    num, den = float(dist).as_integer_ratio()
    q = (num << 64) // den
    return q if side == 0 else SCALE64 - q


def key_violations(values):
    """Number of strict order violations of the key over the given values."""
    pairs = sorted((v, order_key(v)) for v in values)
    return sum(1 for i in range(1, len(pairs)) if pairs[i][1] <= pairs[i - 1][1])


def roundtrip_error(x):
    """Return (abs_error, rel_error_on_dist, rel_error_on_x)."""
    side, dist = split(x)
    x_hat = decode(encode(x))
    abs_err = abs(x_hat - x)
    return abs_err, abs_err / dist, abs_err / x if x else 0.0


def residual_ceiling(dist):
    """Worst-case relative error on `dist` for the two 32-bit options.

    float32 stores x = 1 - dist with half-ulp 2**-25 on [0.5, 1), so its
    residual error is 2**-25 / dist. BZT-R32 is flat at 2**-24.
    """
    return 2.0 ** -25 / dist, 2.0 ** -24

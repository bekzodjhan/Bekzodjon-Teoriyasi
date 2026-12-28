"""BZT-P24 — IEEE-754 binary32, exactly.

The layouts are identical: this module exists to (a) provide an encoder that is *proved*
bit-identical to hardware binary32 from an exact rational input, (b) provide an exact
rational decoder, and (c) anchor the BZT arithmetic mechanism of §10.2 of the
specification (the exact accumulator in `arithmetic.py`), which lives on top of the
unchanged 32-bit storage.

No accuracy claim is made for the layout itself: P24 == binary32.
"""
from __future__ import annotations

import math
from fractions import Fraction

from .reference import floor_log2, pow2, rne_scaled

NBITS = 32
SIGN = 1 << 31
EXP_MASK = 0x7F800000
FRAC_MASK = 0x007FFFFF
MMA = 23                 # stored fraction bits
BIAS = 127
E_MAX = 0xFF
INF = 0x7F800000
NAN_CANON = 0x7FFFFFFF


def encode_frac(x: Fraction | int | str, negative_zero: bool = False) -> int:
    """Exact rational -> binary32 code, round to nearest, ties to even."""
    from .reference import frac as _f
    if isinstance(x, float) and not math.isfinite(x):
        if x != x:
            return NAN_CANON
        return (SIGN if x < 0 else 0) | INF
    if isinstance(x, float) and x == 0.0:
        negative_zero = negative_zero or math.copysign(1.0, x) < 0
    if isinstance(x, str) and x.strip().startswith('-'):
        negative_zero = negative_zero or _f(x) == 0
    a = _f(x)
    sign = SIGN if (a < 0 or (a == 0 and negative_zero)) else 0
    a = abs(a)
    if a == 0:
        return sign
    k = floor_log2(a)
    if k < -126:                                   # subnormal or underflow
        m = rne_scaled(a, -149)
        if m == 0:
            return sign
        if m < (1 << MMA):
            return sign | m
        return sign | (1 << MMA)                   # rounded up to 2^-126
    m = rne_scaled(a, k - MMA)                     # in [2^23, 2^24]
    if m >= (1 << (MMA + 1)):                     # carry into the next binade
        m >>= 1
        k += 1
    if k > 127:
        return sign | INF
    efield = k + BIAS
    return sign | (efield << MMA) | (m - (1 << MMA))


def encode_f64(v: float) -> int:
    """binary64 -> binary32 code (double rounding is impossible for 53->24 bits)."""
    if v != v:
        return NAN_CANON
    if math.isinf(v):
        return (SIGN if v < 0 else 0) | INF
    import struct
    (f32,) = struct.unpack("<I", struct.pack("<f", v if v else 0.0))
    if v == 0.0:
        return SIGN if math.copysign(1.0, v) < 0 else 0
    return f32


def decode_frac(code: int) -> Fraction | float:
    """Code -> exact value. Total: never raises, returns inf/nan floats for specials."""
    code &= 0xFFFFFFFF
    sign = -1 if code & SIGN else 1
    efield = (code >> MMA) & 0xFF
    frac = code & FRAC_MASK
    if efield == E_MAX:
        return math.nan if frac else sign * math.inf
    if efield == 0:
        return sign * Fraction(frac, 1 << MMA) * pow2(-126)
    return sign * Fraction((1 << MMA) | frac, 1 << MMA) * pow2(efield - BIAS)


def decode_f64(code: int) -> float:
    import struct
    return struct.unpack("<f", struct.pack("<I", code & 0xFFFFFFFF))[0]


def is_nan(code: int) -> bool:
    return ((code >> MMA) & 0xFF) == E_MAX and (code & FRAC_MASK) != 0


def is_inf(code: int) -> bool:
    return ((code >> MMA) & 0xFF) == E_MAX and (code & FRAC_MASK) == 0


class P24:
    name = "p24"
    bits = 32
    n_codes = 1 << 32

    def encode_frac(self, x, negative_zero: bool = False) -> int:
        return encode_frac(x, negative_zero)

    def decode_frac(self, code: int):
        return decode_frac(code)

    def decode_f64(self, code: int) -> float:
        return decode_f64(code)

    def quantize(self, x):
        from . import vector
        return vector.q_p24(x)


P24_FORMAT = P24()

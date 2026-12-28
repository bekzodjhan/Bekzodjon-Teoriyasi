"""Baseline posit32, es = 2 — Posit Standard 2022 reference implementation.

Written from the standard's bit definitions and validated against the published posit8
(es=0) and posit16 (es=1) test vectors plus the posit32 anchors in
`tests/test_posit_vectors.py`.

This implementation exists because the encoder in `bench/formats.py` of this repository
drops the sign bit for negative inputs (finding F-01 in `docs/findings.md`), which silently
turns every negative posit value into its absolute value.
"""
from __future__ import annotations

import math

from .reference import floor_log2, frac as _frac

NBITS = 32
ES = 2
MAXPOS = 0x7FFFFFFF
NAR = 0x80000000
SIGN = 1 << 31


def _regime_len(k: int) -> int:
    return (k + 2) if k >= 0 else (-k + 1)


def encode_frac(x, negative_zero: bool = False, nbits: int = NBITS, es: int = ES) -> int:
    a = _frac(x)
    sign_bit, maxpos, nar = 1 << (nbits - 1), (1 << (nbits - 1)) - 1, 1 << (nbits - 1)
    if a != a:                                   # NaN literal cannot reach here
        return nar
    sign = sign_bit if a < 0 else 0
    u = abs(a)
    if u == 0:
        return sign                                  # +0 / (no -0 in posit; kept for symmetry)
    k = floor_log2(u)
    while True:
        q = k >> es                                  # floor(k / 2^es)
        reglen = _regime_len(q)
        fb = (nbits - 1) - reglen - es
        if fb < 0:
            return sign | maxpos
        e = k - q * (1 << es)
        v = u / _pow2(k)                              # in [1,2), exact
        if fb > 60:
            return sign | maxpos
        f = _rne((v - 1) * (1 << fb)) if fb >= 0 else 0
        if f >= (1 << fb):
            f = 0
            e += 1
            if e >= (1 << es):
                e = 0
                k += 1
                continue
        bits = ([1] * (q + 1) + [0]) if q >= 0 else ([0] * (-q) + [1])
        bits += [(e >> i) & 1 for i in range(es - 1, -1, -1)]
        bits += [(f >> i) & 1 for i in range(fb - 1, -1, -1)]
        if len(bits) > nbits - 1:
            return sign | maxpos
        code = 0
        for b in bits:
            code = (code << 1) | b
        code <<= (nbits - 1) - len(bits)
        return sign | code


def _pow2(k: int):
    from fractions import Fraction
    return Fraction(1 << k, 1) if k >= 0 else Fraction(1, 1 << -k)


def _rne(v):
    from .reference import round_half_even
    return round_half_even(v)


def decode_frac(code: int, nbits: int = NBITS, es: int = ES):
    """Code -> value. NaR -> NaN (float)."""
    c = code & ((1 << nbits) - 1)
    if c == (1 << (nbits - 1)):
        return math.nan
    sign = -1 if c & (1 << (nbits - 1)) else 1
    rest = c & ((1 << (nbits - 1)) - 1)
    if rest == 0:
        return 0.0
    idx = nbits - 2
    first = (rest >> idx) & 1
    run = 0
    while idx >= 0 and ((rest >> idx) & 1) == first:
        run += 1
        idx -= 1
    q = run - 1 if first else -run
    idx -= 1                                     # regime terminator
    e = 0
    for _ in range(es):
        e <<= 1
        if idx >= 0:
            e |= (rest >> idx) & 1
        idx -= 1
    mant = 0
    bits = 0
    while idx >= 0:
        mant = (mant << 1) | ((rest >> idx) & 1)
        idx -= 1
        bits += 1
    from fractions import Fraction
    significand = Fraction((1 << bits) + mant, 1 << bits)     # exact, 1 + f
    shift = q * (1 << es) + e
    return sign * significand * (Fraction(1 << shift) if shift >= 0 else Fraction(1, 1 << -shift))


def decode_f64(code: int) -> float:
    v = decode_frac(code)
    if isinstance(v, float):
        return v
    return v.numerator / v.denominator


class Posit32:
    name = "posit32_es2"
    bits = 32
    n_codes = 1 << 32

    def encode_frac(self, x, negative_zero: bool = False) -> int:
        return encode_frac(x)

    def decode_frac(self, code: int):
        return decode_frac(code)

    def decode_f64(self, code: int) -> float:
        return decode_frac(code)

    def quantize(self, x):
        from . import vector
        return vector.q_posit32(x)


POSIT32 = Posit32()

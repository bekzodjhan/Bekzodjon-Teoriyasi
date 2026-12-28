"""Baseline Q16.16 — signed 32-bit fixed point, saturating.

Specified in SPECIFICATION.md §11. Not a candidate format: it has no infinity, no NaN and
a hard range of +-32768. It is the baseline that shows what "uniform absolute step" buys
when range and specials are given up.
"""
from __future__ import annotations

from fractions import Fraction

from .reference import frac as _frac, round_half_even

FBITS = 16
SCALE = 1 << FBITS
MIN_CODE = -(1 << 31)
MAX_CODE = (1 << 31) - 1
MAX_VALUE = Fraction(MAX_CODE, SCALE)
MIN_VALUE = Fraction(MIN_CODE, SCALE)


def encode_frac(x) -> int:
    """Exact rational -> Q16.16 code, round to nearest ties to even, saturating."""
    q = round_half_even(_frac(x) * SCALE)
    if q > MAX_CODE:
        return MAX_CODE
    if q < MIN_CODE:
        return MIN_CODE & 0xFFFFFFFF
    return q & 0xFFFFFFFF


def decode_frac(code: int) -> Fraction:
    c = code & 0xFFFFFFFF
    if c >= (1 << 31):
        c -= 1 << 32
    return Fraction(c, SCALE)


def decode_f64(code: int) -> float:
    return float(decode_frac(code))


class Q1616:
    name = "q16.16"
    bits = 32
    n_codes = 1 << 32

    def encode_frac(self, x, negative_zero: bool = False) -> int:
        return encode_frac(x)

    def decode_frac(self, code: int) -> Fraction:
        return decode_frac(code)

    def decode_f64(self, code: int) -> float:
        return decode_f64(code)

    def quantize(self, x):
        from . import vector
        return vector.q_q1616(x)


Q16_16 = Q1616()

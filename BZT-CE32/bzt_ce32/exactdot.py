"""Exact dot products on the A21 uniform grid (the `acc46` mechanism, in Python).

A value stored by the uniform ring / BODY grid is an integer multiple of 2^-23, so a product
of two of them is an integer multiple of 2^-46 and a sum of products is an *integer*. That is
what makes the exact dot product a single integer add per term in C (`csrc/bzt_fast.c`).

Limitation (measured, not assumed): a value stored with the *hull* grid is not on the 2^-23
grid (its finest binades go to 2^-49) and must not be fed here — see
`test_acc46_rejects_hull_codes`.
"""
from __future__ import annotations

import math
from fractions import Fraction

from .a21 import A21_FIX

SCALE = 1 << 23


def code_units(code: int, fmt=None) -> int:
    """Signed integer k with value = k / 2^23, decoded with `fmt` (default: the uniform grid).

    Raises ValueError when the code is not on the 2^-23 grid, which is the case for inf/NaN,
    for hull-ring codes (their fine binades reach 2^-49) and for small BODY values.
    """
    fmt = fmt or A21_FIX
    v = fmt.decode_frac(code)
    if isinstance(v, float) and not math.isfinite(v):
        raise ValueError("inf/nan has no fixed-point value")
    if v != v:
        raise ValueError("nan has no fixed-point value")
    scaled = abs(Fraction(v)) * SCALE
    if scaled.denominator != 1:
        raise ValueError(f"value {float(v)!r} is not a multiple of 2^-23")
    k = int(scaled)
    return -k if (code >> 31) & 1 else k


def dot(codes_a, codes_b) -> Fraction:
    """Exact sum of a_i * b_i for codes on the 2^-23 grid (no rounding at all)."""
    total = 0
    for ca, cb in zip(codes_a, codes_b):
        total += code_units(ca) * code_units(cb)
    return Fraction(total, 1 << 46)

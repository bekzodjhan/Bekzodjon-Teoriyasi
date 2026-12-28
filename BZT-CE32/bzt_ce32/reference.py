"""Exact reference arithmetic.

Values enter the system as decimal strings (or exact binary64 values), are converted to
`Fraction`, are encoded from that exact rational, and are decoded back to an exact
`Fraction`: every format in this package is dyadic, so no rounding is introduced by the
reference side. Error statistics are computed on exact rationals and converted to binary64
only for printing.

`Decimal` is used to read strings (it keeps every digit the text carries); `float(s)` is
never used as a reference.
"""
from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
from typing import Iterable


def frac(x) -> Fraction:
    """Exact conversion of str / int / Decimal / float / Fraction."""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, str):
        return Fraction(Decimal(x))
    if isinstance(x, Decimal):
        return Fraction(x)
    if isinstance(x, float):
        return Fraction(x)          # exact binary value, not the shortest repr
    return Fraction(x)


def floor_log2(a: Fraction) -> int:
    """Largest k with 2^k <= a, for a > 0. Exact."""
    if a <= 0:
        raise ValueError("floor_log2 needs a > 0")
    num, den = a.numerator, a.denominator
    k = num.bit_length() - den.bit_length()
    if k >= 0:
        if (num >> k) < den:
            k -= 1
    elif (num << -k) < den:
        k -= 1
    return k


def round_half_even(a: Fraction) -> int:
    """Nearest integer to `a`, ties to even."""
    sign = -1 if a < 0 else 1
    a = abs(a)
    q, r = divmod(a.numerator, a.denominator)
    twice = 2 * r
    if twice > a.denominator or (twice == a.denominator and (q & 1)):
        q += 1
    return sign * q


def rne_scaled(a: Fraction, shift: int) -> int:
    """round_half_even(a / 2^shift), exact for any integer `shift`."""
    if shift >= 0:
        return round_half_even(Fraction(a.numerator, a.denominator << shift))
    return round_half_even(Fraction(a.numerator << -shift, a.denominator))


def pow2(e: int) -> Fraction:
    return Fraction(1 << e, 1) if e >= 0 else Fraction(1, 1 << -e)


def percentile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = q * (len(sorted_vals) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    w = pos - lo
    return sorted_vals[lo] * (1 - w) + sorted_vals[hi] * w


def summarise(abs_errs: Iterable[Fraction], rel_errs: Iterable[Fraction | None]) -> dict:
    ae = sorted(float(e) for e in abs_errs)
    rels = [e for e in rel_errs]
    re_ = sorted(float(e) for e in rels if e is not None)
    out = {
        "n": len(ae),
        "exact_hits": sum(1 for e in rels if e is not None and e == 0) + sum(1 for e in rels if e is None),
        "max_abs": ae[-1] if ae else float("nan"),
        "mean_abs": (sum(ae) / len(ae)) if ae else float("nan"),
        "median_abs": percentile(ae, 0.5),
    }
    if re_:
        out.update({
            "max_rel": re_[-1],
            "mean_rel": sum(re_) / len(re_),
            "median_rel": percentile(re_, 0.5),
            "p90_rel": percentile(re_, 0.90),
            "p99_rel": percentile(re_, 0.99),
            "p999_rel": percentile(re_, 0.999),
        })
    else:
        out.update({k: float("nan") for k in
                    ("max_rel", "mean_rel", "median_rel", "p90_rel", "p99_rel", "p999_rel")})
    return out


def rel(x: Fraction, xh) -> Fraction | None:
    if not isinstance(xh, Fraction):
        return Fraction(0) if xh == x else None     # inf/nan handled by caller
    if x == 0:
        return None
    return abs(xh - x) / abs(x)

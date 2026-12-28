"""Boundary, transition and near-integer coverage (handoff document §14.2)."""
from decimal import Decimal
from fractions import Fraction

import pytest

from bzt_ce32 import FORMATS
from bzt_ce32.a21 import A21, A21_FIX, A22, A23
from bzt_ce32.reference import frac, pow2

FORMATS_A = [A21, A21_FIX, A22, A23]

NEAR_INTEGER = ["0.99", "0.999", "0.999999", "1.000001", "1.0000001", "-0.999999",
                "12.999999", "99.9999999", "-12.999999", "2.999999999"]
TINY = ["1e-7", "-1e-7", "1e-12", "3.5e-9", "0.0000001", "-0.0000001"]


@pytest.mark.parametrize("fmt", FORMATS_A)
@pytest.mark.parametrize("s", NEAR_INTEGER + TINY)
def test_documented_values_are_encoded_within_the_class_bound(fmt, s):
    x = Fraction(Decimal(s))
    code = fmt.encode_frac(s)
    got = fmt.decode_frac(code)
    assert isinstance(got, Fraction)
    err = abs(got - x)
    if 1 <= abs(x) < fmt.zone:                     # RING zone
        assert err <= fmt.ring_error_bound(x), (s, float(err), float(fmt.ring_error_bound(x)))
        assert abs(got) < fmt.zone
    else:                                          # BODY
        if abs(x) >= fmt.min_normal():
            bound = abs(x) * fmt.body_rel_bound()
            assert err <= bound * (1 + Fraction(1, 10 ** 6)), (s, float(err), float(bound))
        else:
            assert err <= fmt.min_subnormal() / 2


@pytest.mark.parametrize("fmt", FORMATS_A)
def test_zone_boundary_is_contiguous_and_monotone(fmt):
    z = Fraction(fmt.zone)
    below = [z - pow2(-fmt.F) * k for k in (1, 2, 3)]
    vals = sorted(below + [z] + [z + z * pow2(-fmt.M) * k for k in (1, 2, 3)])
    codes = [fmt.encode_frac(v) for v in vals]
    out = [fmt.decode_frac(c) for c in codes]
    assert all(isinstance(v, Fraction) for v in out)
    assert out == sorted(out)
    assert out[2] <= z <= out[3]


@pytest.mark.parametrize("fmt", FORMATS_A)
def test_every_integer_in_zone_is_exact(fmt):
    for n in range(1, fmt.zone):
        assert fmt.decode_frac(fmt.encode_frac(n)) == n


@pytest.mark.parametrize("fmt", FORMATS_A)
def test_subnormal_staircase(fmt):
    ms = fmt.min_subnormal()
    prev = Fraction(0)
    for k in range(1, 64):
        v = ms * k
        got = fmt.decode_frac(fmt.encode_frac(v))
        assert got == v
        assert got > prev
        prev = got
    # the last subnormal and the first normal are adjacent
    last_sub = fmt.min_normal() - ms
    assert fmt.decode_frac(fmt.encode_frac(last_sub)) == last_sub
    assert fmt.decode_frac(fmt.encode_frac(fmt.min_normal())) == fmt.min_normal()


@pytest.mark.parametrize("fmt", FORMATS_A)
def test_binade_transitions(fmt):
    for e in (-126, -100, -20, -1, 0, 1, 20, fmt.bias - 2, fmt.bias - 1):
        if e < 1 - fmt.bias or e > fmt.bias:
            continue
        base = pow2(e)
        for delta in (-1, 1):
            v = base + delta * pow2(e - fmt.M)
            got = fmt.decode_frac(fmt.encode_frac(v))
            assert isinstance(got, Fraction)
            assert abs(got - v) <= (got if delta > 0 else v) * fmt.body_rel_bound() * 2


@pytest.mark.parametrize("fmt", FORMATS_A)
def test_overflow_threshold(fmt):
    mx = fmt.max_finite()
    assert fmt.decode_frac(fmt.encode_frac(mx)) == mx
    above = mx + mx * pow2(-fmt.M)
    assert fmt.encode_frac(above) == 0x40000000

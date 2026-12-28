"""Q16.16 baseline (SPECIFICATION §11)."""
from fractions import Fraction

import pytest

from bzt_ce32.fixedpoint import MAX_CODE, MAX_VALUE, MIN_VALUE, decode_frac, encode_frac


def test_step_and_range():
    assert encode_frac("0") == 0
    assert encode_frac("1") == 0x00010000
    assert encode_frac("-1") == 0xFFFF0000
    assert decode_frac(encode_frac("0.5")) == Fraction(1, 2)
    assert float(MAX_VALUE) == pytest.approx(32767.99998474121, rel=1e-15)
    assert float(MIN_VALUE) == -32768.0


def test_rounding_is_nearest_even():
    assert encode_frac(Fraction(1, 2 ** 17)) == 0
    assert encode_frac(Fraction(3, 2 ** 17)) == 2
    assert encode_frac(Fraction(-1, 2 ** 17)) == 0


def test_saturates_instead_of_wrapping():
    assert encode_frac("100000") == MAX_CODE
    assert encode_frac("-100000") == 0x80000000
    assert decode_frac(encode_frac("100000")) == MAX_VALUE


def test_absolute_error_bound():
    for k in range(-2000, 2000):
        x = Fraction(k, 997)
        err = abs(decode_frac(encode_frac(x)) - x)
        assert err <= Fraction(1, 2 ** 17)


def test_no_specials_at_all():
    """Documented limitation: Q16.16 cannot represent inf or NaN."""
    import math
    with pytest.raises((ValueError, ZeroDivisionError, OverflowError)):
        encode_frac(float("inf"))

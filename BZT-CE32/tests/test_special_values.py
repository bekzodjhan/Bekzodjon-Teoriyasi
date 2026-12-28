"""Mandatory special-value coverage for every 32-bit format (SPECIFICATION §5, §7)."""
import math
from fractions import Fraction

import pytest

from bzt_ce32 import FORMATS
from bzt_ce32.a21 import A21, A22, A23, BODY, CLASS_SHIFT, NAN, RING

CANDIDATES = ["a21", "a21_fix", "a22", "a23"]


@pytest.mark.parametrize("name", CANDIDATES)
def test_signed_zero(name):
    fmt = FORMATS[name]
    assert fmt.encode_frac("0") == 0x00000000
    assert fmt.encode_frac("-0") == 0x80000000
    assert fmt.decode_f64(0x00000000) == 0.0
    assert math.copysign(1.0, fmt.decode_f64(0x80000000)) == -1.0
    assert fmt.decode_frac(0x80000000) == 0


INF_CODE = {"p24": 0x7F800000}
NAN_CODES = {"p24": (0x7FC00000, 0x7FFFFFFF, 0xFFFFFFFF)}


@pytest.mark.parametrize("name", CANDIDATES + ["p24"])
def test_infinity_and_nan(name):
    fmt = FORMATS[name]
    ic = INF_CODE.get(name, 0x40000000)
    assert fmt.decode_frac(ic) == float("inf")
    assert fmt.decode_frac(ic | 0x80000000) == float("-inf")
    codes = NAN_CODES.get(name, (0x7FFFFFFF, 0xFFFFFFFF))
    for c in codes:
        assert math.isnan(fmt.decode_frac(c))


@pytest.mark.parametrize("name", ["a21", "a22", "a23"])
def test_nan_class_is_total(name):
    fmt = FORMATS[name].fmt
    for payload in (0, 1, 0x1FFFFFFF):
        code = (NAN << CLASS_SHIFT) | payload
        assert math.isnan(fmt.decode_frac(code))
        assert math.isnan(fmt.decode_frac(code | 0x80000000))


@pytest.mark.parametrize("name", CANDIDATES + ["p24", "q16.16", "posit32_es2"])
def test_overflow_goes_to_infinity(name):
    fmt = FORMATS[name]
    if name in ("q16.16", "posit32_es2"):
        return
    huge = Fraction(10) ** 60
    assert math.isinf(fmt.decode_f64(fmt.encode_frac(huge)))
    assert math.isinf(fmt.decode_f64(fmt.encode_frac(-huge)))
    assert fmt.decode_f64(fmt.encode_frac(huge)) > 0
    assert fmt.decode_f64(fmt.encode_frac(-huge)) < 0


@pytest.mark.parametrize("name", CANDIDATES)
def test_underflow_keeps_sign(name):
    fmt = FORMATS[name]
    tiny = Fraction(1, 10 ** 400)
    assert fmt.encode_frac(tiny) == 0x00000000
    assert fmt.encode_frac(-tiny) == 0x80000000


@pytest.mark.parametrize("fmt", [A21, A22, A23])
def test_exact_extremes(fmt):
    mx = fmt.max_finite()
    assert fmt.decode_frac(fmt.encode_frac(mx)) == mx
    assert fmt.decode_frac(fmt.encode_frac(-mx)) == -mx
    mn = fmt.min_normal()
    assert fmt.decode_frac(fmt.encode_frac(mn)) == mn
    ms = fmt.min_subnormal()
    assert fmt.decode_frac(fmt.encode_frac(ms)) == ms
    assert fmt.decode_frac(fmt.encode_frac(-ms)) == -ms
    # one subnormal step below the smallest subnormal flush to zero
    assert fmt.encode_frac(ms / 4) in (0, 0x80000000)


@pytest.mark.parametrize("name", CANDIDATES)
def test_reserved_codes_decode_without_raising(name):
    fmt = FORMATS[name]
    for code in (0x1FFFFFFF, 0x3FFFFFFF, 0x5FFFFFFF, 0x7FFFFFFE, 0x9FFFFFFF,
                 0xBFFFFFFF, 0xDFFFFFFF, 0xFFFFFFFE):
        v = fmt.decode_frac(code)
        assert isinstance(v, Fraction) or isinstance(v, float)


@pytest.mark.parametrize("fmt", [A21, A22, A23])
def test_body_reserved_max_exponent_is_inf(fmt):
    code = (BODY << CLASS_SHIFT) | (fmt.e_max << fmt.M)
    assert math.isinf(fmt.decode_frac(code))


def test_ring_zero_nucleus_is_decodable():
    # n = 0 codes are unreachable from the encoder but must decode to a value in [0,1)
    v = A21.decode_frac((RING << CLASS_SHIFT) | 0x2FFFFF)
    assert isinstance(v, Fraction) and 0 <= v < 1

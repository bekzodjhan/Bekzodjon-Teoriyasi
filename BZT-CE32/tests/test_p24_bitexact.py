"""P24 must be bit-identical to hardware IEEE-754 binary32 — no more, no less."""
import struct
from fractions import Fraction

import numpy as np
import pytest

from bzt_ce32 import FORMATS, p24

rng = np.random.default_rng(20261228)

BOUNDARY = [
    0.0, -0.0, 1.0, -1.0, 2.0, 0.5, 1e-45, -1e-45, 1.1754944e-38, 3.4028235e38,
    3.4028236e38, 1e-38, 1e38, 1.4e-45, 7.0e-46, 1.0 - 2.0 ** -24, 1.0 + 2.0 ** -23,
    2.0 ** -126, 2.0 ** -126 * (1 - 2.0 ** -24), 2.0 ** 128, float("inf"), float("-inf"),
    0.1, 1 / 3, 12.999999, 0.999999, 1.000001, 1.0000001,
]


def _hw(v: float) -> int:
    """Hardware binary32 code for a binary64 value (C cast semantics: overflow -> inf,
    while Python's struct.pack refuses values above FLT_MAX, hence numpy)."""
    return int(np.float32(v).view(np.uint32))


def test_encode_matches_hardware_on_boundaries():
    for v in BOUNDARY:
        if v != v:
            continue
        assert p24.encode_frac(v) == _hw(v), v


def test_encode_matches_hardware_on_random():
    vals = list(rng.standard_normal(40000) * 10.0 ** rng.integers(-40, 39, 40000))
    vals += list(rng.uniform(-1, 1, 10000))
    vals += list(rng.uniform(-1e-44, 1e-44, 1000))
    for v in vals:
        assert p24.encode_frac(v) == _hw(v), v


def test_decode_matches_hardware():
    codes = rng.integers(0, 1 << 32, 200000, dtype=np.uint64)
    for c in codes:
        c = int(c)
        got = p24.decode_frac(c)
        hw = struct.unpack("<f", struct.pack("<I", c))[0]
        if hw != hw:
            assert isinstance(got, float) and got != got
        elif hw in (float("inf"), float("-inf")):
            assert got == hw
        else:
            assert isinstance(got, Fraction) and got == Fraction(hw)


def test_no_layout_claim():
    """The registry entry must be the same object class as an IEEE codec, not a new format."""
    assert FORMATS["p24"].bits == 32
    # every representable binary32 value round-trips through the exact path
    for v in BOUNDARY:
        if v != v or v in (float("inf"), float("-inf")):
            continue
        c = p24.encode_frac(v)
        assert p24.encode_f64(p24.decode_f64(c)) == c


def test_negative_zero_is_preserved():
    assert p24.encode_frac("-0") == 0x80000000
    assert p24.encode_frac("0") == 0
    assert p24.decode_f64(0x80000000) == 0.0
    assert np.signbit(p24.decode_f64(0x80000000))

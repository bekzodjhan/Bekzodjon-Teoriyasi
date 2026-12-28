"""Posit32 es=2 baseline: validation against published test vectors and against the
repository's own implementation (which is correct for positive values only, see F-01)."""
import math
import pathlib
import sys

import pytest

from bzt_ce32.posit import decode_frac, encode_frac

# posit<8,0>: the canonical table from the Posit Standard / posit playground
POSIT8_ES0 = {
    "0.015625": 0x01, "0.03125": 0x02, "0.0625": 0x04, "0.125": 0x08, "0.25": 0x10,
    "0.5": 0x20, "0.625": 0x28, "0.75": 0x30, "1": 0x40, "1.25": 0x48, "1.5": 0x50,
    "1.75": 0x58, "2": 0x60, "3": 0x68, "4": 0x70, "8": 0x78, "64": 0x7F,
    "-1": 0xC0, "-2": 0xE0, "-64": 0xFF,
}


@pytest.mark.parametrize("text,code", POSIT8_ES0.items())
def test_posit8_es0_vectors(text, code):
    assert encode_frac(text, nbits=8, es=0) == code
    assert abs(float(decode_frac(code, 8, 0)) - float(text)) <= 1e-12


def test_posit16_es1_anchor():
    assert encode_frac("1", nbits=16, es=1) == 0x4000
    assert encode_frac("2", nbits=16, es=1) == 0x5000
    assert encode_frac("-1", nbits=16, es=1) == 0xC000


def test_posit32_es2_anchors():
    assert encode_frac("1") == 0x40000000
    assert encode_frac("2") == 0x48000000
    assert encode_frac("3") == 0x4C000000
    assert encode_frac("0.5") == 0x38000000
    assert encode_frac("-1") == 0xC0000000
    assert encode_frac("-0.5") == 0xB8000000


def test_posit32_range_and_nar():
    assert decode_frac(0x7FFFFFFF) == pytest.approx(1.329227995784916e36, rel=1e-12)
    assert decode_frac(1) == pytest.approx(7.52316384526264e-37, rel=1e-12)
    assert math.isnan(decode_frac(0x80000000))
    assert decode_frac(0) == 0.0


def test_posit32_monotone_and_sign_symmetric():
    prev = -math.inf
    for c in range(0, 0x80000000, 7919):
        v = decode_frac(c)
        assert v >= prev
        prev = v
    for c in (1, 2, 1000, 0x40000000, 0x7FFFFFFE):
        assert decode_frac(c | 0x80000000) == -decode_frac(c)


def test_posit_roundtrip_is_idempotent():
    for text in ("0.1", "1e-6", "3.14159", "-2.71828", "12345.678", "1e30", "-1e-30"):
        c = encode_frac(text)
        assert encode_frac(float(decode_frac(c))) == c


@pytest.mark.skipif(not (pathlib.Path(__file__).resolve().parents[2] / "bench" / "formats.py").exists(),
                    reason="repository bench/formats.py not present")
def test_agrees_with_repository_implementation_for_positive_values():
    root = pathlib.Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root))
    from bench.formats import posit_decode, posit_encode       # noqa: E402
    for text in ("0.001", "0.5", "1", "1.5", "3.25", "100", "1e20", "1e-20"):
        mine = encode_frac(text)
        theirs = posit_encode(float(text))
        assert mine == theirs, text
        assert decode_frac(mine) == pytest.approx(posit_decode(theirs), rel=1e-15)

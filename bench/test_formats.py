"""Tests for the numeric formats and for benchmark determinism.

Run:  python3 -m pytest bench/test_formats.py -q
"""
from __future__ import annotations

import json
import math

import numpy as np
import pytest

from bench import tasks as T
from bench.formats import (FORMATS, bzt32_decode, bzt32_encode, bzt32_roundtrip,
                           f32_roundtrip, posit_decode, posit_encode,
                           posit_roundtrip)


def test_bzt32_is_self_contained():
    """Decoding must work from the code alone - no knowledge of the input."""
    x = np.array([0.0, 1e-9, 0.1, 0.3, 0.5, 0.7, 0.999999, 1.0 - 1e-7, 1.0])
    codes = bzt32_encode(x)
    assert codes.dtype == np.uint32
    # decode with a freshly built array holding only the codes
    recovered = bzt32_decode(np.array(codes.tolist(), dtype=np.uint32))
    assert np.allclose(recovered, bzt32_roundtrip(x))


def test_bzt32_equals_float32_below_half():
    """Below 0.5 the hull is inactive: BZT-R32 must be bit-identical to binary32."""
    x = np.linspace(0.0, 0.5, 5001)[:-1]
    assert np.array_equal(bzt32_roundtrip(x), f32_roundtrip(x))


def test_bzt32_residual_near_one():
    """The residual 1-p keeps 24-bit relative precision, binary32 does not."""
    d = 1e-7
    p = 1.0 - d
    bzt_err = abs((1.0 - bzt32_roundtrip(np.array([p]))[0]) - d) / d
    f32_err = abs((1.0 - f32_roundtrip(np.array([p]))[0]) - d) / d
    assert bzt_err < 1e-6            # measured ~4e-9
    assert f32_err > 1e-3            # measured ~6e-2
    assert f32_err / bzt_err > 1e4


def test_bzt32_domain_guard():
    with pytest.raises(ValueError):
        bzt32_encode(np.array([1.5]))
    with pytest.raises(ValueError):
        bzt32_encode(np.array([-0.1]))


def test_posit_known_encodings():
    assert posit_encode(1.0) == 0x40000000
    assert posit_encode(0.5) == 0x38000000
    assert posit_encode(0.25) == 0x30000000
    assert posit_encode(2.0) == 0x48000000
    assert posit_decode(0x40000000) == 1.0
    assert posit_decode(0x38000000) == 0.5


def test_posit_monotonic():
    grid = np.linspace(1e-6, 1e3, 20_000)
    codes = [posit_encode(v) for v in grid]
    assert all(a < b for a, b in zip(codes, codes[1:]))


def test_posit_roundtrip_idempotent():
    for code in range(0x30000000, 0x30000400):
        assert posit_encode(posit_decode(code)) == code


def test_posit_relative_error_bounds():
    """Posit is tapered: 2^-28 near 1, but only ~2^-24 out at 1e6."""
    near = np.logspace(0, 0.3, 2000)                     # 1.0 .. 2.0
    wide = np.logspace(-6, 6, 4000)
    for nbits, near_bound, wide_bound in ((32, 2.0 ** -27, 2.0 ** -23),
                                          (16, 2.0 ** -11, 2.0 ** -7)):
        e_near = np.max(np.abs(posit_roundtrip(near, nbits, 2) - near) / near)
        e_wide = np.max(np.abs(posit_roundtrip(wide, nbits, 2) - wide) / wide)
        assert e_near < near_bound, ("near 1", nbits, e_near)
        assert e_wide < wide_bound, ("wide", nbits, e_wide)


def test_no_randomness_in_benchmark_source():
    for mod in (T,):
        src = open(mod.__file__, encoding="utf-8").read()
        assert "import random" not in src
        assert "np.random" not in src
        assert "random." not in src


def test_task_a_probability_deterministic():
    a = T.task_a_probability()
    b = T.task_a_probability()
    assert json.dumps(a) == json.dumps(b)


def test_softmax_rows_sum_to_one():
    logits = np.array([[1.0, 2.0, 3.0], [0.0, 0.0, 0.0]])
    p = T.softmax(logits)
    assert np.allclose(p.sum(axis=1), 1.0)


def test_telemetry_deterministic_and_orbital():
    a = T.telemetry(500)
    b = T.telemetry(500)
    for k in a:
        assert np.array_equal(a[k], b[k])
    r = np.sqrt(a["pos_x_km"] ** 2 + a["pos_y_km"] ** 2 + a["pos_z_km"] ** 2)
    assert 6900 < float(np.min(r)) < float(np.max(r)) < 7100


def test_cross_entropy_ordering():
    """Measured ordering must hold: float64 best, BZT-R32 far better than binary32."""
    ce = T.task_a_cross_entropy(steps=20_000)
    assert ce["float64"]["rel_err"] < 1e-12
    assert ce["bzt32"]["rel_err"] < 1e-8
    assert ce["float32"]["rel_err"] > 1e-3


def test_margin_ordering():
    rows = T.task_c_endpoint(ends=(1 - 1e-6,), steps=2_000)
    by = {r["format"]: r["margin_rel_err"] for r in rows}
    assert by["float64"] < by["bzt32"] <= by["float32"]
    assert by["bzt32"] < 1e-6
    assert by["float32"] > 1e-4


def test_formats_table_complete():
    assert set(FORMATS) == {"float64", "float32", "bzt32", "posit32", "posit16"}
    assert FORMATS["float64"][1] == 8 and FORMATS["posit16"][1] == 2

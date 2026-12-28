"""Error-bound verification (SPECIFICATION §9). Every bound is checked against exact
rational arithmetic — no binary64 reference is involved."""
from fractions import Fraction

import numpy as np
import pytest

from bzt_ce32.a21 import A21, A21_FIX, A22, A23, A22_FIX, A23_FIX
from bzt_ce32.reference import frac, pow2

rng = np.random.default_rng(7)


def _values(lo, hi, n=4000):
    x = np.exp(rng.uniform(np.log(float(lo)), np.log(float(hi)), n))
    s = rng.choice([-1.0, 1.0], n)
    return [Fraction(float(v)) for v in x * s]


@pytest.mark.parametrize("fmt", [A21, A22, A23])
def test_body_relative_bound(fmt):
    """|F(x)-x| <= |x| * 2^-M for every normal BODY value (and 2^-(M+1) at binade bottom)."""
    worst = Fraction(0)
    for x in _values(fmt.min_normal(), float(fmt.max_finite()), 3000):
        a = abs(x)
        if 1 <= a < fmt.zone:
            continue
        got = fmt.decode_frac(fmt.encode_frac(x))
        err = abs(got - x)
        bound = a * fmt.body_rel_bound()
        assert err <= bound, (float(x), float(err), float(bound))
        worst = max(worst, err / bound)
    assert worst <= 1


@pytest.mark.parametrize("fmt", [A21, A22, A23])
def test_body_half_ulp(fmt):
    """|F(x)-x| <= 0.5 ulp of the containing binade."""
    for x in _values(fmt.min_normal(), float(fmt.max_finite()), 3000):
        a = abs(x)
        if 1 <= a < fmt.zone:
            continue
        e = a.numerator.bit_length() - a.denominator.bit_length()
        if pow2(e) > a:
            e -= 1
        if e < 1 - fmt.bias:
            continue
        half_ulp = pow2(e - fmt.M - 1)
        got = fmt.decode_frac(fmt.encode_frac(x))
        assert abs(got - x) <= half_ulp, (float(x), float(abs(got - x)), float(half_ulp))


@pytest.mark.parametrize("fmt", [A21_FIX, A22_FIX, A23_FIX])
def test_ring_absolute_bound_is_magnitude_independent(fmt):
    """RING fix grid: |F(x)-x| <= 2^-(F+1) for every 1 <= |x| < 2^N."""
    step = fmt.ring_step
    worst = 0.0
    for x in _values(1.0, fmt.zone - 1e-6, 4000):
        got = fmt.decode_frac(fmt.encode_frac(x))
        err = abs(got - x)
        assert err <= step, (float(x), float(err), float(step))
        worst = max(worst, float(err / step))
    assert worst > 0.4            # the bound is tight, not vacuous


def test_uniform_ring_error_does_not_grow_with_magnitude():
    """The point of the uniform zone: the absolute error at 127.9 equals the one at 1.1."""
    errs = []
    for base in (1.0, 2.0, 17.0, 64.0, 127.0):
        x = Fraction(base) + Fraction("0.3141592653589793238")
        errs.append(float(abs(A21_FIX.decode_frac(A21_FIX.encode_frac(x)) - x)))
    assert max(errs) <= A21_FIX.ring_step
    assert max(errs) < 10 * min(errs)


def test_hull_error_is_proportional_to_the_gap():
    """Gap-relative grid: the absolute error scales with the distance to the integer."""
    gaps = ["0.1", "0.01", "0.001", "0.0001"]
    errs = []
    for g in gaps:
        x = Fraction(17) + Fraction(g)
        errs.append(float(abs(A21.decode_frac(A21.encode_frac(x)) - x)))
    for a, b in zip(errs, errs[1:]):
        assert b < a / 3      # one decade of gap -> at least 3x smaller error


def test_uniform_ring_beats_float32_above_two():
    for base in (4.0, 16.0, 64.0, 127.0):
        x = Fraction(base) + Fraction(1, 3)
        e_a21 = float(abs(A21_FIX.decode_frac(A21_FIX.encode_frac(x)) - x))
        e_f32 = float(abs(Fraction(np.float32(float(x)).item()) - x))
        assert e_a21 < e_f32, (base, e_a21, e_f32)


def test_hull_versus_float32_is_gap_dependent():
    """Measured, not assumed. The gap grid trades mid-cell accuracy for near-integer
    accuracy: at 1 + 0.49 it loses ~60x, at 127 + 1e-4 it wins ~5*10^3x. Both directions
    are asserted so the trade-off cannot be silently dropped from the report."""
    for base, gap, should_win in ((1.0, "0.49", False), (1.0, "0.0001", True),
                                  (127.0, "0.49", True), (127.0, "0.0001", True),
                                  (127.0, "0.00001", True)):
        x = Fraction(base) + Fraction(gap)
        e_fmt = float(abs(A21.decode_frac(A21.encode_frac(x)) - x))
        e_f32 = float(abs(Fraction(np.float32(float(x)).item()) - x))
        assert (e_fmt < e_f32) is should_win, (base, gap, e_fmt, e_f32)


@pytest.mark.parametrize("fmt", [A21, A22, A23])
def test_subnormal_absolute_bound(fmt):
    step = fmt.min_subnormal()
    for k in range(1, 200):
        x = step * k + step / 3
        got = fmt.decode_frac(fmt.encode_frac(x))
        assert abs(got - x) <= step / 2


def test_hull_grid_gap_relative_bound():
    """hull_flt: |F(x)-x| <= d * 2^-(K-S+1) with d the gap to the nearest cell end."""
    fmt = A21
    K = fmt.F - 1
    rel = pow2(-(K - fmt.hull_s + 1))
    for gap in ("0.001", "0.01", "0.1", "0.3", "0.49"):
        d = Fraction(gap)
        for n in (1, 3, 40, 127):
            if n >= fmt.zone:
                continue
            for x in (n + d, -n - d):
                got = fmt.decode_frac(fmt.encode_frac(x))
                err = abs(got - x)
                assert err <= d * rel, (gap, n, float(err), float(d * rel))


def test_fix_beats_hull_for_mid_cell_and_loses_near_integers():
    """The measured trade-off between the two ring grids (both are in the package)."""
    d_mid = Fraction("0.3")
    x_mid = 1 + d_mid
    e_fix = abs(A21_FIX.decode_frac(A21_FIX.encode_frac(x_mid)) - x_mid)
    e_hull = abs(A21.decode_frac(A21.encode_frac(x_mid)) - x_mid)
    assert e_fix < e_hull
    x_near = 1 + Fraction("0.0000001")
    e_fix = abs(A21_FIX.decode_frac(A21_FIX.encode_frac(x_near)) - x_near)
    e_hull = abs(A21.decode_frac(A21.encode_frac(x_near)) - x_near)
    assert e_hull < e_fix

"""Monotone rounding and value-ordered codes (SPECIFICATION §8)."""
import numpy as np
import pytest

from bzt_ce32 import FORMATS
from bzt_ce32.a21 import A21, A21_FIX, A22, A23, order_key
from bzt_ce32.reference import frac, pow2

rng = np.random.default_rng(4242)
FORMATS_A = ["a21", "a21_fix", "a22", "a23"]


def _samples(n=20000):
    xs = list(np.exp(rng.uniform(-9, 9, n)) * rng.choice([-1.0, 1.0], n))
    xs += list(rng.uniform(-200, 200, n // 2))
    xs += list(np.arange(-140, 140, 0.25))
    for k in range(0, 8):
        xs += [1.0 - 10.0 ** -k, 1.0 + 10.0 ** -k, -1.0 + 10.0 ** -k, 12.0 + 10.0 ** -k]
    return sorted(set(xs))


@pytest.mark.parametrize("name", FORMATS_A)
def test_rounding_is_monotone(name):
    fmt = FORMATS[name]
    xs = _samples()
    vals = [fmt.decode_f64(fmt.encode_frac(x)) for x in xs]
    for a, b in zip(vals, vals[1:]):
        assert a <= b


@pytest.mark.parametrize("name", FORMATS_A)
def test_rounding_is_monotone_across_the_zone_edge(name):
    fmt = FORMATS[name]
    z = float(fmt.fmt.zone)
    xs = [z * (1 - 2.0 ** -k) for k in range(10, 30)]
    xs += [z] + [z * (1 + 2.0 ** -k) for k in range(10, 30)]
    vals = [fmt.decode_f64(fmt.encode_frac(x)) for x in sorted(xs)]
    for a, b in zip(vals, vals[1:]):
        assert a <= b


@pytest.mark.parametrize("name", FORMATS_A)
def test_no_negative_error_band(name):
    """x1 < x2 must never produce F(x1) > F(x2), also for negative pairs."""
    fmt = FORMATS[name]
    xs = _samples(4000)
    for x in xs[:2000]:
        y = -x
        a, b = fmt.decode_f64(fmt.encode_frac(min(x, y))), fmt.decode_f64(fmt.encode_frac(max(x, y)))
        assert a <= b


@pytest.mark.parametrize("name", FORMATS_A)
def test_class_order_holds_within_each_class(name):
    """Inside one class the raw code order is the numeric order (SPECIFICATION §8)."""
    fmt = FORMATS[name]
    xs = [x for x in _samples(4000) if x == x]
    for cls_want in (0, 1):
        codes = [c for c in (fmt.encode_frac(x) for x in xs) if ((c >> 29) & 3) == cls_want]
        pairs = sorted(((c, fmt.decode_f64(c)) for c in codes), key=lambda p: order_key(p[0]))
        vals = [v for _, v in pairs]
        assert vals == sorted(vals), cls_want


@pytest.mark.parametrize("name", FORMATS_A)
def test_bit_sortability_is_impossible_with_the_ring_zone(name):
    """Documented limitation, asserted so it cannot regress silently.

    BODY covers [0,1) u [2^N, inf): one class owns two disjoint magnitude ranges while the
    class field is a monotone function of the code. A value just below 1 therefore sorts
    above every RING code although it is smaller. A sortable variant needs
    RING = [0, 2^N), which costs the relative accuracy near zero (docs/design-decisions.md D-4).
    """
    fmt = FORMATS[name]
    z = float(fmt.fmt.zone)
    c_small, c_mid, c_large = (fmt.encode_frac(v) for v in (0.5, 2.0, z))
    assert ((c_small >> 29) & 3) == 1 and ((c_large >> 29) & 3) == 1
    assert ((c_mid >> 29) & 3) == 0
    order = [v for _, v in sorted(((order_key(c), v) for c, v in
                                   ((c_small, 0.5), (c_mid, 2.0))), key=lambda p: p[0])]
    assert order == [2.0, 0.5]          # bit order says 2.0 < 0.5, which is false
    assert order_key(c_large) > order_key(c_small)


@pytest.mark.parametrize("fmt", [A21, A22, A23])
def test_ring_grid_is_strictly_increasing(fmt):
    prev = fmt.u_of_r(0)
    for r in range(1, min(1 << fmt.F, 20000)):
        cur = fmt.u_of_r(r)
        assert cur > prev
        prev = cur

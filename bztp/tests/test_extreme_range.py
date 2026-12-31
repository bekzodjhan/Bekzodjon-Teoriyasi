"""The block scale rule is stated, not silenced (audit: `bztp/codec.py` emitted a
RuntimeWarning on a block whose finite range overflows a float64).

Rule: empty block, constant block, a range that does not fit a float64, or a tolerance scale
below 1e-290 all mean "store the block exactly" (eb = 0). No numpy warning may escape.
"""
import numpy as np
import pytest

from bztp import codec


@pytest.mark.parametrize("tol", [0.0, 1e-3, 0.25])
def test_extreme_range_is_exact_and_quiet(tol):
    x = np.array([-1e308, 1e308, 0.0, 1e308, -1e308])
    with np.errstate(all="raise"):
        blob = codec.encode(x, tol)
        back = codec.decode(blob)
    assert np.array_equal(back, x), "an unrepresentable range must degrade to exact storage"


def test_empty_block_encodes_and_decodes():
    blob = codec.encode(np.zeros(0), 1e-3)
    assert codec.decode(blob).size == 0


def test_constant_block_is_exact_and_small():
    x = np.full(1000, 3.25)
    blob = codec.encode(x, 1e-3)
    assert np.array_equal(codec.decode(blob), x)
    assert len(blob) < 200


def test_ordinary_tolerance_still_bounds_the_error():
    rng = np.random.default_rng(7)
    x = np.sort(rng.normal(size=4096)) * 10.0
    tol = 1e-3
    back = codec.decode(codec.encode(x, tol))
    span = x.max() - x.min()
    assert np.max(np.abs(back - x)) <= tol * span * (1 + 1e-12)

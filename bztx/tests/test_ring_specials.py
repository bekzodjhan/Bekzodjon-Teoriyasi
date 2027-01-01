"""NaN and infinity are outside the BZT-R value set: typed rejection, not a leaked builtin.

`math.floor(nan)` raises ValueError and `math.floor(inf)` raises OverflowError, so before this
change `ring.encode` leaked an implementation detail. The contract is now explicit: a
`CodecError`, which is a `ValueError` subclass, so existing `except ValueError` callers keep
working.
"""
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "v2-yadro-halqa"))

from bzt3 import ring  # noqa: E402


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_encode_rejects_non_finite_with_a_typed_error(value):
    with pytest.raises(ring.CodecError):
        ring.encode(value)


@pytest.mark.parametrize("value", [float("nan"), float("inf")])
def test_decompose_rejects_non_finite_too(value):
    with pytest.raises(ring.CodecError):
        ring.decompose(value)


def test_codec_error_is_a_value_error_for_backwards_compatibility():
    assert issubclass(ring.CodecError, ValueError)


@pytest.mark.parametrize("value", [0.0, 1.0, -2.5, 100.4, 101 - 1e-6, -0.75])
def test_finite_values_still_encode_within_their_bound(value):
    code = ring.encode(value)
    assert abs(ring.decode(code) - value) <= ring.max_abs_error(code)


def test_the_message_names_the_value():
    with pytest.raises(ring.CodecError, match="nan|inf"):
        ring.encode(float("nan"))

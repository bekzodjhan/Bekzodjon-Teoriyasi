"""The vectorised quantisers must agree with the normative scalar path exactly."""
import numpy as np
import pytest

from bzt_ce32 import FORMATS

rng = np.random.default_rng(5)


def _samples(n=4000):
    xs = np.exp(rng.uniform(-12, 12, n)) * rng.choice([-1.0, 1.0], n)
    xs = np.concatenate([xs, rng.uniform(-200, 200, n // 2),
                         np.arange(0, 130, 0.37), rng.uniform(-1e-6, 1e-6, n // 4)])
    return xs


@pytest.mark.parametrize("name", ["a21", "a21_fix", "a22", "a23"])
def test_a21_vectorised_matches_scalar(name):
    fmt = FORMATS[name]
    xs = _samples()
    vec = fmt.quantize(xs)
    for x, v in zip(xs, vec):
        if not np.isfinite(x):
            continue
        ref = fmt.decode_f64(fmt.encode_frac(float(x)))
        if ref == 0 and v == 0:
            continue
        assert v == ref, (float(x), v, ref)


@pytest.mark.parametrize("name", ["p24", "q16.16", "posit32_es2"])
def test_baseline_vectorised_matches_scalar(name):
    fmt = FORMATS[name]
    xs = _samples()
    vec = fmt.quantize(xs)
    for x, v in zip(xs, vec):
        if not np.isfinite(x):
            continue
        ref = fmt.decode_f64(fmt.encode_frac(float(x)))
        assert v == ref or (v != v and ref != ref), (float(x), v, ref)

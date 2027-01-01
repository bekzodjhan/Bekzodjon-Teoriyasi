import numpy as np
import pytest

from bztp.codec import decode, encode

T = np.arange(5000) / 100.0
CASES = {
    "empty": np.array([]),
    "one": np.array([3.5]),
    "constant": np.full(300, 7.0),
    "smooth": np.sin(T) * 1e4,
    "gaps": np.where(np.arange(5000) % 7 == 0, np.nan, np.cos(T)),
    "special": np.array([np.inf, -np.inf, np.nan, -0.0, 5e-324, 1e308, -1e308]),
    "rough": np.modf(np.sin(T) * 43758.5453)[0],
    "offset": 1e15 + T,
}


@pytest.mark.parametrize("name", CASES)
@pytest.mark.parametrize("backend", ["zstd", "lzma"])
def test_lossless_is_bit_exact(name, backend):
    x = CASES[name]
    y = decode(encode(x, 0.0, block=1000, backend=backend))
    assert np.array_equal(x.view(np.int64), y.view(np.int64))


@pytest.mark.parametrize("name", CASES)
@pytest.mark.parametrize("tol", [1e-2, 1e-6, 1e-12])
def test_bound_holds(name, tol):
    x = CASES[name]
    y = decode(encode(x, tol, block=1000))
    f = np.isfinite(x)
    assert np.array_equal(x[~f].view(np.int64), y[~f].view(np.int64))
    if f.any():
        with np.errstate(over="ignore", invalid="ignore"):
            span = x[f].max() - x[f].min()
            err = np.where(x[f] == y[f], 0.0, np.abs(x[f] - y[f]))
        assert err.max() <= (tol * span if np.isfinite(span) else 0.0)


def test_random_access():
    x = CASES["smooth"]
    blob = encode(x, 0.0, block=512)
    assert np.array_equal(decode(blob, only_block=3), x[1536:2048])


def test_every_single_bit_flip_in_payload_is_rejected():
    blob = encode(CASES["smooth"][:200], 1e-4, backend="zstd")
    for i in range(len(blob) * 8):
        bad = bytearray(blob)
        bad[i // 8] ^= 1 << (i % 8)
        with pytest.raises((ValueError, IndexError)):
            decode(bytes(bad))


def test_truncation_is_rejected():
    blob = encode(CASES["smooth"], 1e-4)
    for cut in (0, 10, 30, len(blob) // 2, len(blob) - 1):
        with pytest.raises(ValueError):
            decode(blob[:cut])

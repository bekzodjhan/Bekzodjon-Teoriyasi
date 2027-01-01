import numpy as np

from bztx import container


def test_non_finite_samples_survive():
    x = np.sin(np.arange(3000) / 50.0)
    x[[0, 1, 700, 2999]] = [np.nan, np.inf, -np.inf, np.nan]
    y = container.decode_object(container.encode_object({"x": x}, 1e-4))[0]["x"]
    f = np.isfinite(x)
    assert np.array_equal(x[~f].view(np.int64), y[~f].view(np.int64))
    assert np.abs(x[f] - y[f]).max() <= 1e-4 * np.ptp(x[f])

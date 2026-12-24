"""Tests for the BZT-X modules. Run: python3 -m pytest bztx/tests -q"""
import math

import numpy as np
import pytest

from bztx.bzt_float import (decode_lossless, decode_lossy, encode_lossless,
                            encode_lossy)
from bztx.formats import (FORMATS, linear_takum_decode, linear_takum_encode,
                          takum_decode, takum_encode)
from bztx.mathcheck import CHECKS
from bztx.vector import bzt16_decode, bzt16_encode, bzt16_encode_block


# ------------------------------------------------------------------ takum

@pytest.mark.parametrize("value,code", [
    (1.0, 0x40000000),          # D=1, r=0, c=0, m=0  -> sqrt(e)^0
    (0.6065306597, 0x38000000),  # e^-1/2 -> l = -1, c=-1, m=0
])
def test_takum_known_codes(value, code):
    assert takum_encode(value) == code
    assert takum_decode(code) == pytest.approx(value, rel=1e-6)


def test_takum_roundtrip_and_monotonicity():
    g = np.logspace(-15, 15, 800)
    r = FORMATS["takum32"][0](g)
    assert np.max(np.abs(r - g) / g) < 2 ** -22
    codes = [takum_encode(v) for v in g]
    assert all(a < b for a, b in zip(codes, codes[1:]))


def test_takum_special_values():
    assert takum_decode(1 << 31) != takum_decode(1 << 31)      # NaR -> NaN
    assert takum_decode(0) == 0.0
    assert math.isinf(takum_decode(0x7FFFFFFF)) is False
    assert takum_encode(float("nan")) == 1 << 31


def test_linear_takum_negative_branch():
    for v in (-0.5, -2.0, -3.7, 0.1, 3.7):
        assert linear_takum_decode(linear_takum_encode(v)) == pytest.approx(v, rel=1e-6)


# ------------------------------------------------------------------ BZT-Float

def test_lossless_is_bit_exact():
    x = np.concatenate([np.sin(np.linspace(0, 30, 3000)),
                        [0.0, -0.0, np.inf, -np.inf, np.nan, 5e-324,
                         np.finfo(np.float64).max]])
    y = decode_lossless(encode_lossless(x))
    assert np.array_equal(x.view(np.uint64), y.view(np.uint64))


def test_lossless_random_bit_patterns():
    rng = np.random.default_rng(1)
    raw = rng.integers(0, 2 ** 63, 1000, dtype=np.uint64).view(np.float64)
    y = decode_lossless(encode_lossless(raw))
    assert np.array_equal(raw.view(np.uint64), y.view(np.uint64))


def test_lossy_bound_holds_on_negative_and_large():
    for v in (np.linspace(-5e6, 5e6, 20000), np.linspace(1e9, 1e9 + 1e-3, 5000)):
        rec, bound = decode_lossy(encode_lossy(v))
        assert np.max(np.abs(rec - v)) <= bound


def test_lossy_rejects_non_finite():
    with pytest.raises(ValueError):
        encode_lossy(np.array([1.0, np.nan]))


def test_decoders_reject_truncation_and_corruption():
    x = np.linspace(0, 1, 500)
    for blob, dec in ((encode_lossless(x), decode_lossless),
                      (encode_lossy(x), decode_lossy)):
        with pytest.raises(ValueError):
            dec(blob[:-1])
        bad = bytearray(blob)
        bad[-1] ^= 0xFF
        with pytest.raises(ValueError):
            dec(bytes(bad))


# ------------------------------------------------------------------ vector

def test_bzt16_block_accuracy():
    rng = np.random.default_rng(2)
    v = rng.standard_normal(32) * 3 + 10
    code, lo, rngv = bzt16_encode_block(v)
    back = bzt16_decode(code.reshape(1, -1), np.array([[lo]]), np.array([[rngv]]))[0]
    assert np.max(np.abs(back - v)) <= rngv * 2 ** -7
    assert code.dtype == np.uint16


# ------------------------------------------------------------------ audit join

def test_mathcheck_has_no_unexpected_failures():
    verdicts = {r["id"]: r["verdict"] for r in (fn() for fn in CHECKS)}
    fails = [k for k, v in verdicts.items() if v == "FAIL"]
    assert fails in ([], ["M6"]), fails     # M6 (NaN/Inf in BZT-R) is documented


# ------------------------------------------------------------------ BZT-2L

def test_twolayer_roundtrip_and_bound():
    from bztx.twolayer import decode, encode
    x = 7000 + 300 * np.sin(np.linspace(0, 40, 30000)) + 4 * np.sin(np.linspace(0, 900, 30000))
    for bits in (10, 14, 18):
        blob = encode(x, bits=bits)
        rec, info = decode(blob)
        assert rec.shape == x.shape
        assert np.max(np.abs(rec - x)) <= info["analytic_bound"] * 1.0000001


def test_twolayer_residual_meets_target():
    from bztx.twolayer import decode, encode
    x = np.linspace(0, 20, 8192)
    blob = encode(x, bits=10, rel_tol=1e-6)
    rec, info = decode(blob)
    assert np.max(np.abs(rec - x)) <= np.ptp(x) * 1e-6 * 1.0000001
    assert info["residual_count"] > 0


def test_twolayer_rejects_corruption():
    from bztx.twolayer import decode, encode
    blob = encode(np.linspace(-1, 1, 4096), bits=14)
    for bad in (blob[:-1], blob[:20], b"BZ2L" + blob[4:40]):
        with pytest.raises(ValueError):
            decode(bad)
    mutated = bytearray(blob)
    mutated[len(mutated) // 2] ^= 0xFF
    with pytest.raises(ValueError):
        decode(bytes(mutated))


def test_twolayer_negative_and_constant():
    from bztx.twolayer import decode, encode
    x = np.linspace(-5e6, 5e6, 10000)
    rec, _ = decode(encode(x, bits=16))
    assert np.max(np.abs(rec - x)) <= np.ptp(x) * 2 ** -10 * 1.0000001
    flat = np.full(1000, 3.25)
    rec, _ = decode(encode(flat, bits=12))
    assert np.allclose(rec, flat)


# ------------------------------------------------------------------ native kernel

def _native():
    native = pytest.importorskip("bztx.native")
    try:
        native.build()
    except RuntimeError as e:                       # no C compiler on this machine
        pytest.skip(f"no C toolchain: {e}")
    return native


def test_native_is_byte_identical_to_python():
    native = _native()
    from bztx.twolayer import encode as py_encode
    rng = np.random.default_rng(7)
    cases = [
        7000 + 300 * np.sin(np.linspace(0, 40, 20_000)) + 5 * np.sin(np.linspace(0, 900, 20_000)),
        np.linspace(-5e6, 5e6, 20_000),
        rng.standard_normal(20_000),
        np.round(rng.standard_normal(20_000) * 100),
        np.full(5000, 3.25),
        np.concatenate([np.zeros(3000), np.ones(3000)]),
    ]
    for x in cases:
        for bits, block in ((10, 1024), (14, 1024), (18, 512), (12, 333)):
            assert py_encode(x, bits=bits, block=block) == native.encode(x, bits=bits, block=block)


def test_native_decodes_python_and_back():
    native = _native()
    from bztx.twolayer import decode as py_decode
    from bztx.twolayer import encode as py_encode
    x = np.linspace(-5e6, 5e6, 10_000)
    blob_py = py_encode(x, bits=16)
    blob_c = native.encode(x, bits=16)
    assert np.array_equal(py_decode(blob_c)[0], native.decode(blob_py)[0])


def test_native_rejects_corruption():
    native = _native()
    blob = native.encode(np.linspace(0, 1, 5000), bits=14)
    bad = bytearray(blob)
    bad[len(bad) // 2] ^= 0xFF
    with pytest.raises(ValueError):
        native.decode(bytes(bad))


def test_native_threads_do_not_change_the_stream():
    native = _native()
    from bztx.twolayer import encode as py_encode
    x = 7000 + 300 * np.sin(np.linspace(0, 40, 40_000))
    native.set_threads(1)
    serial = native.encode(x, bits=14)
    native.set_threads(0)
    for _ in range(3):
        assert native.encode(x, bits=14) == serial
    assert serial == py_encode(x, bits=14)
    native.set_threads(1)


def test_residual_off_still_decodes():
    from bztx.twolayer import decode, encode
    x = np.linspace(0, 20, 5000)
    blob = encode(x, bits=10, residual=False, rel_tol=1e-9)   # needs residuals, refused
    rec, info = decode(blob)
    assert info["residual_count"] == 0
    assert rec.shape == x.shape
    assert np.max(np.abs(rec - x)) > 1e-6          # bound is not claimed without them


def test_encode_best_respects_the_bound_and_beats_a_fixed_block():
    from bztx.twolayer import decode, encode, encode_best
    x = 7000 + 300 * np.sin(np.linspace(0, 40, 20_000)) + 5 * np.sin(np.linspace(0, 900, 20_000))
    span = float(np.ptp(x))
    blob, info = encode_best(x, 1e-2)
    rec, _ = decode(blob)
    assert float(np.max(np.abs(rec - x))) / span <= 1e-2 * 1.0000001
    assert info["block"] in (512, 1024, 2048, 4096, 8192, 16384)
    fixed = encode(x, bits=10, block=1024, residual=True, rel_tol=1e-2)
    assert len(blob) <= len(fixed)


def test_encode_best_rejects_impossible_target():
    from bztx.twolayer import encode_best
    x = np.linspace(0, 1, 500)
    try:
        encode_best(x, 1e-12, bits_range=range(9, 12))
    except ValueError:
        return
    raise AssertionError("expected ValueError for an unreachable tolerance")


def test_horizons_parser_handles_a_real_response_shape():
    from bztx.orbital import _parse
    text = (
        "Target body name: Parker Solar Probe (Sun)  {source: -96}\n"
        "$$SOE\n"
        "2460310.500000000, A.D. 2024-Jan-01 00:00:00.0000, 1.0E+07, 2.0E+07, "
        "3.0E+07, 1.5E+01, -2.5E+01, 3.5E+01,\n"
        "2460310.520833333, A.D. 2024-Jan-01 00:30:00.0000, 1.1E+07, 2.1E+07, "
        "3.1E+07, 1.6E+01, -2.6E+01, 3.6E+01,\n"
        "$$EOE\n"
    )
    ch = _parse(text)
    assert len(ch["X"]) == 2
    assert ch["X"][1] == 1.1e7 and ch["VZ"][0] == 3.5e1


def test_horizons_parser_rejects_empty_block():
    from bztx.orbital import _parse
    try:
        _parse("no ephemeris here")
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_block_extremes_are_exact_without_residuals():
    """d == 0 used to decode to 0.5 (frexp(0)), i.e. half the block range."""
    from bztx.twolayer import decode, encode
    x = np.linspace(0.0, 1.0, 8)
    blob = encode(x, bits=9, block=8, residual=False, rel_tol=0.0)
    rec, _ = decode(blob)
    assert abs(rec[0]) <= 2 ** -32 and abs(rec[-1] - 1.0) <= 2 ** -32
    assert float(np.max(np.abs(rec - x))) <= 2 ** -4


def test_carry_never_sends_a_midpoint_to_the_far_octave():
    """d = 0.4995 rounded up used to land on 0.125 (k += 1 instead of k -= 1)."""
    from bztx.twolayer import dec_d, enc_d
    for d in (0.4995, 0.49999, 0.5, 0.375, 0.3125):
        got = float(dec_d(enc_d(np.array([d]), 3), 3)[0])
        assert abs(got - d) <= 2 ** -4, (d, got)


def test_residual_free_error_stays_inside_the_documented_bound():
    from bztx.twolayer import decode, encode
    rng = np.random.default_rng(11)
    for bits in (9, 13, 17, 21, 25):
        bound = 2.0 ** -((bits - 1 - 5) + 1)
        for _ in range(12):
            x = rng.standard_normal(400) * 10.0 ** rng.integers(-3, 3)
            blob = encode(x, bits=bits, block=64, residual=False, rel_tol=0.0)
            rec, _ = decode(blob)
            span = float(np.ptp(x)) or 1.0
            assert float(np.max(np.abs(rec - x))) / span <= bound * 1.05


def test_a_wide_base_replaces_the_residual_layer():
    """Below 2^-20 the old cap forced residuals; with 40 bits it must not."""
    from bztx.twolayer import decode, encode_best
    t = np.linspace(0, 1, 2000)
    x = np.sin(6.0 * t) + 0.01 * t
    blob, info = encode_best(x, 1e-7, blocks=(512, 2000))
    rec, _ = decode(blob)
    assert float(np.max(np.abs(rec - x))) / float(np.ptp(x)) <= 1e-7 * 1.0000001
    assert info["residual"] is False and info["bits"] > 20


def test_wide_streams_round_trip_and_keep_the_bound():
    from bztx.twolayer import decode, encode
    rng = np.random.default_rng(3)
    x = np.cumsum(rng.standard_normal(600)) + 100.0
    for bits in (26, 31, 36):
        blob = encode(x, bits=bits, block=256, residual=False, rel_tol=0.0)
        rec, _ = decode(blob)
        bound = 2.0 ** -((bits - 6) + 1)
        assert float(np.max(np.abs(rec - x))) / float(np.ptp(x)) <= bound * 1.05


def test_the_taper_floor_is_two_to_the_minus_32():
    """EBITS = 5 pins a hull value at 2^-32 of the range; wider mantissas cannot help."""
    from bztx.twolayer import decode, encode
    x = np.linspace(-1.0, 1.0, 500)
    wide = encode(x, bits=40, block=500, residual=False, rel_tol=0.0)
    rec, _ = decode(wide)
    err = float(np.max(np.abs(rec - x))) / 2.0
    assert 2.0 ** -33 <= err <= 2.0 ** -31.5


def test_lvlh_quaternion_from_a_real_orbit_is_normalised():
    from bztx.mission import lvlh_quaternion
    from bztx.orbital import load
    try:
        iss = load("ISS")
    except FileNotFoundError:
        return
    pos = np.stack([iss["X"], iss["Y"], iss["Z"]], axis=1)[:200]
    vel = np.stack([iss["VX"], iss["VY"], iss["VZ"]], axis=1)[:200]
    q = lvlh_quaternion(pos, vel)
    assert q.shape == (200, 4)
    assert np.allclose(np.linalg.norm(q, axis=1), 1.0, atol=1e-12)


def test_decimate_keeps_bursts_and_drops_the_rest():
    from bztx.mission import decimate
    x = np.arange(100.0)
    g = decimate(x, 10, 30)
    assert list(g[:10]) == list(range(10))
    assert g[10] == 40.0 and g.size == 30


def test_the_ten_year_omni2_npz_matches_its_metadata():
    import json
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[2]
    npz, meta = root / "data/omni2_2015_2024.npz", root / "data/omni2_2015_2024.json"
    if not (npz.exists() and meta.exists()):
        return
    m = json.loads(meta.read_text(encoding="utf-8"))
    with np.load(npz) as z:
        for ch, n in m["hours_per_channel"].items():
            assert z[ch].size == n, (ch, z[ch].size, n)
            assert int(np.isfinite(z[ch]).sum()) == m["valid_per_channel"][ch]
    assert len(m["sha256_raw"]) == 10


def test_split_cost_adds_up_and_is_never_a_win():
    """The exponent-stream idea is rejected by this measurement, so pin it."""
    import lzma

    from bztx.bitplanes import split_cost
    from bztx.orbital import load
    from bztx.twolayer import encode_best
    try:
        x = load("Moon")["X"]
    except FileNotFoundError:
        return
    blob, _ = encode_best(x, 1e-2, wrap=lambda b: lzma.compress(b, preset=6))
    cost = split_cost(blob)
    assert cost["split"] == cost["side"] + cost["expo"] + cost["mant"]
    assert cost["split"] >= cost["whole"]


def test_long_series_specs_are_real_horizons_requests():
    from bztx.orbital_long import LONG
    for name, cfg in LONG.items():
        assert set(cfg) >= {"command", "center", "start", "stop", "step"}, name
        assert cfg["start"] < cfg["stop"]


def test_every_backend_roundtrips_the_same_blob():
    """A backend is a wrapper around one blob; none of them may change the bytes."""
    import lzma

    from bztx.backends import _backends
    from bztx.orbital import load
    from bztx.twolayer import decode, encode_best
    try:
        x = load("Moon")["X"]
    except FileNotFoundError:
        return
    blob, _ = encode_best(x, 1e-2, wrap=lambda b: lzma.compress(b, preset=6))
    for name, fn in _backends().items():
        packed = fn(blob)
        assert len(packed) < len(blob), name
        assert len(packed) > 0
    rec, _ = decode(blob)
    assert np.allclose(rec, x, atol=1e-2 * float(np.ptp(x)) + 1e-12)


def test_multi_channel_container_is_never_larger_than_the_parts():
    """Six streams joined and compressed once must not exceed the per-stream sum."""
    import lzma

    from bztx.orbital import load
    from bztx.twolayer import encode_best
    try:
        ch = load("Moon")
    except FileNotFoundError:
        return
    z = lambda b: lzma.compress(b, preset=6)  # noqa: E731
    blobs = [encode_best(ch[c], 1e-2, wrap=z)[0] for c in ("X", "Y", "Z", "VX", "VY", "VZ")]
    assert len(z(b"".join(blobs))) <= sum(len(z(b)) for b in blobs)


def test_container_roundtrip_respects_every_channel_bound():
    from bztx.container import decode_object, encode_object
    from bztx.orbital import load
    try:
        chans = load("Moon")
    except FileNotFoundError:
        return
    for tol in (1e-2, 1e-3):
        blob = encode_object(chans, tol)
        back, info = decode_object(blob)
        assert sorted(back) == sorted(chans)
        assert info["tol"] == tol
        for name, x in chans.items():
            err = float(np.max(np.abs(back[name] - x))) / (float(np.ptp(x)) or 1.0)
            assert err <= tol, (name, tol, err)


def test_container_is_smaller_than_the_channels_coded_alone():
    import lzma

    from bztx.container import decode_object, encode_object
    from bztx.orbital import load
    from bztx.twolayer import encode_best
    try:
        chans = load("Moon")
    except FileNotFoundError:
        return
    z = lambda b: lzma.compress(b, preset=6)  # noqa: E731
    together = len(encode_object(chans, 1e-2))
    separate = sum(len(z(encode_best(x, 1e-2, wrap=z)[0])) for x in chans.values())
    assert together < separate
    assert len(decode_object(encode_object(chans, 1e-2))[0]) == len(chans)


def test_container_rejects_foreign_and_truncated_bytes():
    import pytest

    from bztx.container import decode_object, encode_object
    from bztx.orbital import load
    try:
        chans = load("Moon")
    except FileNotFoundError:
        return
    blob = encode_object(chans, 1e-2)
    with pytest.raises(ValueError):
        decode_object(b"not a container at all")
    with pytest.raises(ValueError):
        decode_object(blob[:-8])

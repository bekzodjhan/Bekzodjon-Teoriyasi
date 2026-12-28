"""Round-trip and code-space structure (handoff document §14.4)."""
import numpy as np
import pytest

from bzt_ce32 import FORMATS
from bzt_ce32.a21 import A21, A21_FIX, A22, A23, BODY, CLASS_SHIFT, RING

rng = np.random.default_rng(99)
FORMATS_A = ["a21", "a21_fix", "a22", "a23"]


@pytest.mark.parametrize("name", FORMATS_A)
def test_encode_is_idempotent(name):
    fmt = FORMATS[name]
    for _ in range(3000):
        v = float(np.exp(rng.uniform(-6, 6)) * rng.choice([-1, 1]))
        c = fmt.encode_frac(v)
        assert fmt.encode_frac(fmt.decode_f64(c)) == c


def _documented_non_canonical(fmt, code) -> bool:
    """Codes the encoder never emits (SPECIFICATION §7): they decode, but re-encoding
    lands on the canonical code for the same value."""
    cls = (code >> CLASS_SHIFT) & 3
    if cls == RING:
        return ((code & 0x1FFFFFFF) >> fmt.F) == 0          # n = 0 nucleus
    if cls == BODY:
        payload = code & 0x1FFFFFFF
        efield = payload >> fmt.M
        if efield == fmt.e_max:
            return True                                      # reserved -> inf
        v = abs(fmt.decode_frac(code))
        return 1 <= v < fmt.zone                             # BODY inside the ring zone
    return True                                              # INF/NaN payload variants


@pytest.mark.parametrize("name", FORMATS_A)
def test_random_codes_decoded_value_is_preserved_or_code_is_non_canonical(name):
    fmt = FORMATS[name]
    codes = rng.integers(0, 1 << 32, 50000, dtype=np.uint64)
    for c in codes:
        c = int(c)
        v = fmt.decode_frac(c)
        back = fmt.encode_frac(v)
        v2 = fmt.decode_frac(back)
        if isinstance(v, float) and v != v:
            assert isinstance(v2, float) and v2 != v2
            continue
        if back == c:
            continue
        if _documented_non_canonical(fmt.fmt, c):
            if isinstance(v, float):                    # inf / NaN classes
                assert v2 == v or (v2 != v2 and v != v)
            else:
                # non-canonical codes may snap to the nearest grid point, never further
                assert abs(v2 - v) <= fmt.fmt.ring_step * 2, (hex(c), float(v), hex(back), float(v2))
        else:
            assert v2 == v, (hex(c), float(v), hex(back), float(v2))


@pytest.mark.parametrize("name", FORMATS_A)
def test_ring_codes_are_canonical(name):
    """Every RING code with n >= 1 decodes to a value that re-encodes to the same code."""
    fmt = FORMATS[name].fmt
    n_max = min(fmt.zone - 1, 40)
    for n in range(1, n_max + 1):
        for r in (0, 1, 2, 7, 12345, (1 << fmt.F) - 1, (1 << fmt.F) // 2):
            code = (RING << CLASS_SHIFT) | (n << fmt.F) | r
            v = fmt.decode_frac(code)
            assert fmt.encode_frac(v) == code


@pytest.mark.parametrize("name", FORMATS_A)
def test_body_codes_inside_the_zone_are_non_canonical_but_valid(name):
    """The spec says BODY may encode 1 <= |x| < 2^N; the encoder then prefers RING."""
    fmt = FORMATS[name].fmt
    code = (BODY << CLASS_SHIFT) | ((fmt.bias << fmt.M) | 1)      # 1 + 2^-M
    v = fmt.decode_frac(code)
    assert v is not None
    enc = fmt.encode_frac(v)
    assert ((enc >> CLASS_SHIFT) & 3) == RING


@pytest.mark.parametrize("name", ["a21", "a22", "a23"])
def test_all_codes_of_a_nucleus_are_distinct_and_increasing(name):
    fmt = FORMATS[name].fmt
    seen = []
    for r in range(0, 1 << 10):
        seen.append(fmt.decode_frac((RING << CLASS_SHIFT) | (5 << fmt.F) | r))
    assert seen == sorted(seen)
    assert len(set(seen)) == len(seen)

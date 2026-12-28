"""Reproductions of defects found in the existing BZT code base (docs/findings.md).

Each test asserts the *bug*, so the report stays tied to executable evidence. Nothing here
imports the old code into the new package: the old modules are loaded from their own paths
and left untouched (they are also copied to `archive/` for provenance).
"""
import importlib.util
import math
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]          # repository root
RING_PATH = ROOT / "v2-yadro-halqa" / "bzt3" / "ring.py"
BENCH_PATH = ROOT / "bench" / "formats.py"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pytestmark = pytest.mark.skipif(not RING_PATH.exists(), reason="v2 ring.py not present")


@pytest.fixture(scope="module")
def ring():
    return _load("bzt3_ring_under_test", RING_PATH)


# ---------------------------------------------------------------- F-02
def test_f02_documented_minus_1e7_violation_does_not_reproduce(ring):
    """The handoff document (§5.6) reports that -1e-7 exceeds its own error bound
    (1.0e-16 > 5.0e-17). Against the archived `v2-yadro-halqa/bzt3/ring.py` it does not:
    the code is (-1, RING, k=6, m=1e6) and the decoded value is exact to 4.5e-24.

    Recorded as a finding: the document's numbers came from a local V3 file that is not in
    the repository, so they cannot be verified and must not be quoted as measurements.
    """
    from decimal import Decimal
    from fractions import Fraction
    text = "-0.0000001"
    x = Fraction(Decimal(text))
    code = ring.encode(float(text))
    got = ring.decode(code)
    bound = ring.max_abs_error(code)
    assert code == (-1, ring.RING, 6, 1000000)
    assert abs(Fraction(got) - x) <= bound


def test_f02b_the_new_format_has_no_cancellation_path():
    """Same value through BZT-A21: exact rational decode, and the residual is stored in its
    own binade instead of being recomputed as `1 - f` near the nucleus."""
    from fractions import Fraction
    from bzt_ce32.a21 import A21, A21_FIX
    x_text = "-0.0000001"
    x = Fraction(x_text)
    for fmt in (A21, A21_FIX):
        got = fmt.decode_frac(fmt.encode_frac(x_text))
        assert abs(got - x) <= abs(x) * fmt.body_rel_bound()


# ---------------------------------------------------------------- F-03
def test_f03_bits_count_ignores_the_ring(ring):
    """`ring.bits()` never uses the ring index, so the 'ring bits shrink' test in
    v2-yadro-halqa/tests/test_bzt3.py passes vacuously."""
    shallow = ring.encode(0.95)
    deep = ring.encode(0.9999999)
    assert shallow[1] == ring.RING and deep[1] == ring.RING
    assert shallow[2] != deep[2]                     # different ring depth
    assert ring.bits(shallow) == ring.bits(deep)     # same reported width -> vacuous


def test_f03b_ring_bits_overstate_the_saving(ring):
    """The width claim also ignores the nucleus width, so it is not a bit budget at all."""
    code = ring.encode(2 ** 40 + 0.999)
    assert ring.bits(code) == 49
    assert (2 ** 40).bit_length() + 1 + 4 > 40        # the nucleus alone needs 41 bits


# ---------------------------------------------------------------- F-04
def test_f04_ring_bound_is_unreachable_for_large_nuclei(ring):
    """The ring keeps working at n = 1e9 (code holds k=6, m=1192093), but the promised
    bound 5e-14 is below half an ulp of the nucleus (ulp(1e9) = 1.19e-7), and a binary64
    input cannot even carry a residual that small: 101 - 1e-15 == 101.0.

    Same class of defect as the repository's own `bztx/mathcheck.py` M4/M5, kept here
    because it is the reason the new design stores the residual in its own field.
    """
    n = 10 ** 9
    bound = 0.5 * 10 ** -(6 + 6 + 1)
    assert bound < math.ulp(float(n)) / 2
    assert 101 - 1e-15 == 101.0
    x = n + 0.99999999999
    code = ring.encode(x)
    # binary64 rounds the input to 1000000001.0, so the ring never triggers at this nucleus
    assert code == (n + 1, 0, 0, 0) and code[1] == ring.BODY


# ---------------------------------------------------------------- F-05
def test_f05_documented_v2_layout_cannot_separate_1_from_1_plus_1e7(ring):
    """The handoff document's V2 layout (1 sign + 16 nucleus + 5 ring + 10 mantissa) is
    reconstructed from §7 of the document; with 10 mantissa bits on the decimal fraction
    the value 1.0000001 collapses onto 1.0."""
    def v2_encode(x, p=None):
        n = math.floor(x)
        f = x - n
        ring_id = 0
        if f > 0.9:                       # ring zone of the documented design
            ring_id = 16
            f = 1.0 - f
        mant = int(round(f * 1023))
        return (0, n, ring_id, mant)

    a = v2_encode(1.0)
    b = v2_encode(1.0000001)
    assert a == b                        # same code: the increment is lost by construction
    c = v2_encode(123.456)
    assert c[1] < 65536                  # 16-bit nucleus caps the integer part


# ---------------------------------------------------------------- F-01
@pytest.mark.skipif(not BENCH_PATH.exists(), reason="bench/formats.py not present")
def test_f01_repository_posit_encoder_drops_the_sign():
    """`bench/formats.py::posit_encode` shifts the sign bit out of the word for negative
    inputs, so every negative posit value decodes as its absolute value."""
    sys.path.insert(0, str(ROOT))
    from bench.formats import posit_decode, posit_encode
    for v in (-1.0, -2.0, -0.5, -3.25):
        code = posit_encode(v, 32, 2)
        assert code >= (1 << 32)                        # wider than 32 bits
        assert posit_decode(code, 32, 2) == abs(v)      # sign lost

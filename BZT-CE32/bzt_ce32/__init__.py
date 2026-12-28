"""BZT-CE32 — 32-bit numeric format research package.

Public API:
    FORMATS            registry: p24, a21, a21_hull, a22, a23, q16.16, posit32_es2, float64
    A21, A21_HULL, A22, A23   AdaptiveFormat parameter sets
    encode_frac / decode_frac per format object
    ExactAccum         exact binned accumulator (BZT-P24 arithmetic mechanism)
    correctly_rounded  exact operation + one rounding, for the adaptive formats
"""
from .a21 import (A21, A21_FIX, A22, A22_FIX, A23, A23_FIX, AdaptiveFormat,
                  order_key)
from .arithmetic import ExactAccum, correctly_rounded, dot_exact
from .codecs import BASELINES, CANDIDATES, FORMATS, roundtrip
from .fixedpoint import Q16_16
from .p24 import P24_FORMAT
from .posit import POSIT32
from .reference import frac, summarise

__version__ = "1.0.0"

__all__ = [
    "FORMATS", "CANDIDATES", "BASELINES", "A21", "A21_FIX", "A22", "A22_FIX",
    "A23", "A23_FIX",
    "AdaptiveFormat", "order_key", "ExactAccum", "correctly_rounded", "dot_exact",
    "Q16_16", "P24_FORMAT", "POSIT32", "frac", "summarise", "roundtrip",
]

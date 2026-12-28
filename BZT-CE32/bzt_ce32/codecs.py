"""Format registry.

`FORMATS` maps a name to an object exposing `encode_frac`, `decode_frac`, `decode_f64` and
`quantize` (vectorised). The scalar exact path is normative for every format.
"""
from __future__ import annotations

import numpy as np

from .a21 import A21, A21_FIX, A22, A22_FIX, A23, A23_FIX, HybridFormat
from .fixedpoint import Q16_16
from .p24 import P24_FORMAT
from .posit import POSIT32
from . import vector


class _Adaptive:
    def __init__(self, fmt):
        self.fmt = fmt
        self.name = fmt.name
        self.bits = 32
        self.n_codes = 1 << 32

    def encode_frac(self, x, negative_zero: bool = False) -> int:
        return self.fmt.encode_frac(x, negative_zero)

    def decode_frac(self, code: int):
        return self.fmt.decode_frac(code)

    def decode_f64(self, code: int) -> float:
        return self.fmt.decode_f64(code)

    def quantize(self, x):
        return vector.q_a21(x, self.fmt)


class _F64:
    name = "float64"
    bits = 64
    n_codes = None

    def encode_frac(self, x, negative_zero: bool = False) -> int:
        raise TypeError("float64 is a reference, not a 32-bit format")

    def decode_frac(self, code):
        raise TypeError

    def decode_f64(self, code):
        raise TypeError

    def quantize(self, x):
        return np.asarray(x, dtype=np.float64)


FORMATS = {
    "p24": P24_FORMAT,
    "a21h": _Adaptive(HybridFormat()),
    "a21": _Adaptive(A21),
    "a21_fix": _Adaptive(A21_FIX),
    "a22": _Adaptive(A22),
    "a22_fix": _Adaptive(A22_FIX),
    "a23": _Adaptive(A23),
    "a23_fix": _Adaptive(A23_FIX),
    "q16.16": Q16_16,
    "posit32_es2": POSIT32,
    "float64": _F64(),
}

# formats that are 32-bit and fully specified (usable as storage candidates)
CANDIDATES = ("p24", "a21h", "a21", "a21_fix", "a22", "a23")
BASELINES = ("q16.16", "posit32_es2")


def roundtrip(name: str, x):
    fmt = FORMATS[name]
    return fmt.decode_frac(fmt.encode_frac(x))

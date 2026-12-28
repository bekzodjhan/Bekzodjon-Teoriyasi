"""Arithmetic for the BZT-CE32 formats.

Two mechanisms are defined by the specification and implemented here:

1. `correctly_rounded` (§10.1) — compute the exact real result on the exact operand values
   and round once into the format. One rounding, `<= 0.5 ulp` error by construction, no
   dependence on evaluation order inside the operation. This is the operator contract for
   A21/A22/A23.

2. `ExactAccum` (§10.2) — the BZT-P24 mechanism: 32-bit *storage* stays IEEE binary32, but
   a reduction (`Σ a_i`, `Σ a_i b_i`) is accumulated in an exact fixed-point window and
   rounded once at the end. The result is the correctly rounded sum of the exact products
   for every length and every ordering.
"""
from __future__ import annotations

import math
from fractions import Fraction

from . import p24

# Window of the exact accumulator: values are represented as  acc / 2^ACC_SCALE.
# A binary32 product is m*2^e with |m| < 2^48 and e >= -298, so ACC_SCALE = 340 leaves
# 42 bits of headroom below the smallest product and 132 bits above the largest.
ACC_SCALE = 340


def _m_e(x: float) -> tuple[int, int]:
    """Exact decomposition x = m * 2^e with integer m."""
    m, e = math.frexp(x)
    return int(m * (1 << 53)), e - 53


def code_m_e(code: int) -> tuple[int, int]:
    """binary32 code -> (m, e) with the value m * 2^e, exactly."""
    code &= 0xFFFFFFFF
    sign = -1 if code & p24.SIGN else 1
    efield = (code >> 23) & 0xFF
    frac = code & 0x7FFFFF
    if efield == 0:
        return sign * frac, -149
    return sign * ((1 << 23) | frac), efield - 150


class ExactAccum:
    """Exact binned accumulator (a single wide integer is the exact bin array)."""

    def __init__(self):
        self.acc = 0
        self.n = 0
        self.nan = False
        self.inf = 0          # +1 / -1 once an infinity is absorbed

    def add_product(self, a: float, b: float) -> None:
        if not (math.isfinite(a) and math.isfinite(b)):
            self._special_mul(a, b)
            return
        ma, ea = _m_e(a)
        mb, eb = _m_e(b)
        self.acc += (ma * mb) << (ea + eb + ACC_SCALE)
        self.n += 1

    def add_code_product(self, ca: int, cb: int) -> None:
        ma, ea = code_m_e(ca)
        mb, eb = code_m_e(cb)
        self.acc += (ma * mb) << (ea + eb + ACC_SCALE)
        self.n += 1

    def add(self, x: float) -> None:
        if not math.isfinite(x):
            self._special_add(x)
            return
        m, e = _m_e(x)
        self.acc += m << (e + ACC_SCALE)
        self.n += 1

    def _special_mul(self, a, b):
        if math.isnan(a) or math.isnan(b):
            self.nan = True
        elif a == 0.0 or b == 0.0:
            self.nan = True                      # 0 * inf
        else:
            s = 1 if (a > 0) == (b > 0) else -1
            self.inf = s if self.inf == 0 or self.inf == s else 0
            if self.inf == 0:
                self.nan = True

    def _special_add(self, x):
        if math.isnan(x):
            self.nan = True
        else:
            s = 1 if x > 0 else -1
            self.inf = s if self.inf == 0 or self.inf == s else 0
            if self.inf == 0:
                self.nan = True

    @property
    def exact(self) -> Fraction:
        return Fraction(self.acc, 1 << ACC_SCALE)

    def to_frac(self) -> Fraction:
        if self.nan:
            return Fraction(0)
        return self.exact

    def to_f64(self) -> float:
        if self.nan:
            return math.nan
        if self.inf:
            return math.inf if self.inf > 0 else -math.inf
        return float(self.exact)

    def to_f32(self) -> float:
        if self.nan:
            return math.nan
        if self.inf:
            return math.inf if self.inf > 0 else -math.inf
        return p24.decode_f64(p24.encode_frac(self.exact))


def dot_exact(a, b) -> Fraction:
    """Exact Σ a_i b_i of two float sequences."""
    acc = ExactAccum()
    for x, y in zip(a, b):
        acc.add_product(float(x), float(y))
    return acc.exact


def dot_exact_codes(ca, cb) -> Fraction:
    acc = ExactAccum()
    for x, y in zip(ca, cb):
        acc.add_code_product(int(x), int(y))
    return acc.exact


# ------------------------------------------------------------------ §10.1 operators

_NAN_POS = 0x7FFFFFFF
_NAN_NEG = 0xFFFFFFFF


def _is_nan(v) -> bool:
    return isinstance(v, float) and math.isnan(v)


def _is_inf(v) -> bool:
    return isinstance(v, float) and math.isinf(v)


def _signed_nan(negative: bool) -> int:
    return _NAN_NEG if negative else _NAN_POS


def correctly_rounded(fmt, op: str, ca: int, cb: int) -> int:
    """`op` in {add, sub, mul, div} on two codes of `fmt`, correctly rounded."""
    va, vb = fmt.decode_frac(ca), fmt.decode_frac(cb)
    sa, sb = bool(ca & 0x80000000), bool(cb & 0x80000000)
    if _is_nan(va):
        return _signed_nan(sa)
    if _is_nan(vb):
        return _signed_nan(sb)
    if op in ("add", "sub"):
        if op == "sub":
            sb = not sb
            vb = -vb if not _is_inf(vb) else (-vb)
        if _is_inf(va) or _is_inf(vb):
            if _is_inf(va) and _is_inf(vb):
                if sa != sb:
                    return _NAN_POS                          # inf + (-inf)
                return 0x40000000 | (0x80000000 if sa else 0)
            s = sa if _is_inf(va) else sb
            return 0x40000000 | (0x80000000 if s else 0)
        return fmt.encode_frac(va + vb)
    if op == "mul":
        if _is_inf(va) or _is_inf(vb):
            if va == 0 or vb == 0:
                return _NAN_POS
            s = (sa != sb)
            return 0x40000000 | (0x80000000 if s else 0)
        return fmt.encode_frac(va * vb)
    if op == "div":
        if _is_inf(va) and _is_inf(vb):
            return _NAN_POS
        if _is_inf(va):
            s = (sa != sb)
            return 0x40000000 | (0x80000000 if s else 0)
        if _is_inf(vb):
            return fmt.encode_frac(Fraction(0)) if not sa and not sb else fmt.encode_frac(Fraction(0))
        if vb == 0:
            if va == 0:
                return _NAN_POS
            s = (sa != sb)
            return 0x40000000 | (0x80000000 if s else 0)
        return fmt.encode_frac(va / vb)
    raise ValueError(f"unknown op {op!r}")


def op_f64(fmt, op: str, ca: int, cb: int) -> float:
    """Convenience: correctly-rounded operation, returned as binary64."""
    return fmt.decode_f64(correctly_rounded(fmt, op, ca, cb))

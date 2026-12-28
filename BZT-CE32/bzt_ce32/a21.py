"""BZT-A21 / A22 / A23 — the adaptive class format (BODY + RING).

One machine, three parameter sets (see SPECIFICATION.md §2). The class field spends two
bits, the RING class spends them on a nucleus (the integer part, which fixes the absolute
quantization step) and the BODY class spends them on range.

Everything here is exact: input is a `Fraction`, output is a `Fraction` for finite values
and a float for ±inf / NaN. `decode` is total over all 2^32 codes (§7).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

from .reference import floor_log2, frac as _frac, pow2, rne_scaled

RING, BODY, INF, NAN = 0, 1, 2, 3
CLASS_SHIFT = 29
SIGN = 1 << 31
CANON_NAN = 0x7FFFFFFF
CANON_INF = 0x40000000


@dataclass(frozen=True)
class AdaptiveFormat:
    name: str
    E: int
    M: int
    N: int
    F: int
    grid: str = "fix"          # "fix" | "hull_flt"
    hull_s: int = 5            # shift bits of the hull_flt gap grid

    # ---- derived constants -------------------------------------------------
    @property
    def bias(self) -> int:
        return (1 << (self.E - 1)) - 1

    @property
    def e_max(self) -> int:
        return (1 << self.E) - 1

    @property
    def zone(self) -> int:
        return 1 << self.N

    @property
    def ring_step(self):
        """Max absolute quantization error of the RING class with the uniform grid."""
        return pow2(-(self.F + 1))

    def ring_error_bound(self, x: Fraction) -> Fraction:
        """Theoretical |F(x)-x| bound inside the RING zone for this grid (SPECIFICATION §9)."""
        if self.grid == "fix":
            return self.ring_step
        a = abs(x)
        n = a.numerator // a.denominator
        u = a - n
        d = min(u, 1 - u)
        K = self.F - 1
        if d == 0:
            return pow2(-((1 << self.hull_s) + 2)) / 2
        return d * pow2(-(K - self.hull_s + 1))

    def body_rel_bound(self):
        return pow2(-(self.M + 1))

    # ---- grids -------------------------------------------------------------
    def u_of_r(self, r: int) -> Fraction:
        """The monotone map ring-code -> fraction of the cell."""
        if self.grid == "fix":
            return Fraction(r, 1 << self.F)
        if r == 0:                       # canonical zero offset
            return Fraction(0)
        K = self.F - 1
        side = r >> K
        j = r & ((1 << K) - 1)
        if side:                        # mirror the upper half so that code order is
            j = (1 << K) - 1 - j        # value order on both halves of the cell
        m2 = K - self.hull_s
        g = ((1 << self.hull_s) - 1) - (j >> m2)
        m = j & ((1 << m2) - 1)
        d = pow2(-(g + 2)) * (1 + Fraction(m, 1 << m2))
        return (1 - d) if side else d

    def r_of_u(self, u: Fraction) -> int:
        """Approximate inverse used as the seed of an exact neighbour search."""
        if self.grid == "fix":
            return rne_scaled(u, -self.F)
        if u == 0:
            return 0
        K = self.F - 1
        side = 1 if u > Fraction(1, 2) else 0
        d = (1 - u) if side else u
        m2 = K - self.hull_s
        if d >= Fraction(1, 2):
            g, m = 0, (1 << m2) - 1
        else:
            g = -floor_log2(d) - 2
            if g < 0:
                g, m = 0, (1 << m2) - 1
            else:
                if g > (1 << self.hull_s) - 1:
                    g, m = (1 << self.hull_s) - 1, 0
                else:
                    m = rne_scaled(d * pow2(g + 2) - 1, -m2)
                    if m >= (1 << m2):
                        m = 0
                        g -= 1
                        if g < 0:
                            g, m = 0, (1 << m2) - 1
        j = (((1 << self.hull_s) - 1 - g) << m2) | m
        if side:
            j = (1 << K) - 1 - j
        return (side << K) | j

    # ---- BODY --------------------------------------------------------------
    def _body(self, a: Fraction):
        """|x| = a > 0 -> (payload, exact value) or None for overflow."""
        m_bits, bias, e_max = self.M, self.bias, self.e_max
        k = floor_log2(a)
        if k < 1 - bias:                                   # subnormal
            m = rne_scaled(a, 1 - bias - m_bits)
            if m <= 0:
                return (0, Fraction(0))                    # underflow to zero
            if m >= (1 << m_bits):
                return ((1 << m_bits), pow2(1 - bias))     # rounded up to min normal
            return (m, Fraction(m, 1 << m_bits) * pow2(1 - bias))
        efield = k + bias
        if efield > e_max - 1:
            return None
        m = rne_scaled(a, k - m_bits)
        if m >= (1 << (m_bits + 1)):
            m >>= 1
            k += 1
            efield = k + bias
            if efield > e_max - 1:
                return None
        value = pow2(k) * Fraction(m, 1 << m_bits)
        return ((efield << m_bits) | (m - (1 << m_bits)), value)

    def _ring_candidates(self, a: Fraction):
        """Nearest ring code plus its neighbours, exactly evaluated."""
        n = a.numerator // a.denominator
        u = a - n
        r0 = self.r_of_u(u)
        top = 1 << self.F
        out = []
        for dr in (-2, -1, 0, 1, 2):
            for dn in (0, 1):
                nn, rr = n + dn, r0 + dr
                while rr < 0:
                    rr += top
                    nn -= 1
                while rr >= top:
                    rr -= top
                    nn += 1
                if 1 <= nn < self.zone:
                    out.append(((nn << self.F) | rr, nn + self.u_of_r(rr)))
        return out

    # ---- encode ------------------------------------------------------------
    def encode_frac(self, x, negative_zero: bool = False) -> int:
        if isinstance(x, float) and not math.isfinite(x):
            if x != x:
                return CANON_NAN
            return (SIGN if x < 0 else 0) | CANON_INF
        if isinstance(x, float) and x == 0.0:
            negative_zero = negative_zero or math.copysign(1.0, x) < 0
        if isinstance(x, str) and x.strip().startswith('-'):
            negative_zero = negative_zero or _frac(x) == 0
        a = _frac(x)
        sign = SIGN if (a < 0 or (a == 0 and negative_zero)) else 0
        a = abs(a)
        if a == 0:
            return sign
        body = self._body(a)
        if body is None:
            return sign | CANON_INF
        if body[1] == 0:                      # underflow -> canonical +-0
            return sign
        cands = [((BODY << CLASS_SHIFT) | body[0], body[1])]
        if 1 <= a < self.zone:
            cands += [((RING << CLASS_SHIFT) | p, v) for p, v in self._ring_candidates(a)]
        best = min(cands, key=lambda cv: (abs(cv[1] - a), (cv[0] >> CLASS_SHIFT) & 3, cv[0]))
        return sign | best[0]

    # ---- decode ------------------------------------------------------------
    def decode_frac(self, code: int):
        code &= 0xFFFFFFFF
        sign = -1 if code & SIGN else 1
        cls = (code >> CLASS_SHIFT) & 3
        payload = code & ((1 << CLASS_SHIFT) - 1)
        if cls == NAN:
            return math.nan
        if cls == INF:
            return sign * math.inf
        if cls == BODY:
            efield = payload >> self.M
            f = payload & ((1 << self.M) - 1)
            if efield == self.e_max:
                return sign * math.inf
            if efield == 0:
                return sign * Fraction(f, 1 << self.M) * pow2(1 - self.bias)
            return sign * Fraction((1 << self.M) | f, 1 << self.M) * pow2(efield - self.bias)
        n = payload >> self.F
        r = payload & ((1 << self.F) - 1)
        return sign * (n + self.u_of_r(r))

    def decode_f64(self, code: int) -> float:
        v = self.decode_frac(code)
        if isinstance(v, Fraction):
            if v == 0:
                return -0.0 if code & SIGN else 0.0
            return v.numerator / v.denominator
        return v

    # ---- handy bounds ------------------------------------------------------
    def max_finite(self) -> Fraction:
        return pow2(self.bias) * Fraction((1 << (self.M + 1)) - 1, 1 << self.M)

    def min_normal(self) -> Fraction:
        return pow2(1 - self.bias)

    def min_subnormal(self) -> Fraction:
        return Fraction(1, 1 << self.M) * pow2(1 - self.bias)


# Canonical grids are the gap-relative ("hull") ones: measured 10^3..10^6 times better than
# the uniform grid for gaps below 0.01 while staying within ~1x of binary32 mid-cell
# (results/accuracy.csv, docs/design-decisions.md D-2). The uniform variants are kept and
# measured as `*_fix`.
A21 = AdaptiveFormat("a21", E=8, M=21, N=7, F=22, grid="hull_flt")
A22 = AdaptiveFormat("a22", E=7, M=22, N=6, F=23, grid="hull_flt")
A23 = AdaptiveFormat("a23", E=6, M=23, N=5, F=24, grid="hull_flt")
A21_FIX = AdaptiveFormat("a21_fix", E=8, M=21, N=7, F=22, grid="fix")
A22_FIX = AdaptiveFormat("a22_fix", E=7, M=22, N=6, F=23, grid="fix")
A23_FIX = AdaptiveFormat("a23_fix", E=6, M=23, N=5, F=24, grid="fix")
A21_HULL = A21                      # historical alias (same object)
A21_HULL_S4 = AdaptiveFormat("a21_s4", E=8, M=21, N=7, F=22, grid="hull_flt", hull_s=4)
A21_HULL_S6 = AdaptiveFormat("a21_s6", E=8, M=21, N=7, F=22, grid="hull_flt", hull_s=6)


def order_key(code: int) -> int:
    """Value-monotone unsigned key (§8). Works for any of the A-formats."""
    code &= 0xFFFFFFFF
    return (code ^ 0x80000000) if code < 0x80000000 else (~code & 0xFFFFFFFF)


class HybridFormat:
    """BZT-A21H: A21's geometry with *both* ring grids available (class field selects).

    class 00 = hull ring, 01 = BODY, 10 = uniform ring (payload 0 = infinity), 11 = NaN.
    The encoder picks the grid with the smaller exact error, so inside [1,128) the bound is
    min(2^-23, d * 2^-17): the uniform grid covers the middle of a cell, the hull grid covers
    the near-integer region. It dominates both parent grids pointwise (docs/findings F-08).
    """

    name = "a21h"

    def __init__(self, base=None):
        self.base = base or A21
        self.N, self.F, self.M = self.base.N, self.base.F, self.base.M
        self.hull_s, self.zone, self.E = self.base.hull_s, self.base.zone, self.base.E

    def _candidates(self, a: Fraction):
        cands = []
        body = self.base._body(a)
        if body is not None and body[1] != 0:
            cands.append(((BODY << CLASS_SHIFT) | body[0], body[1]))
        if 1 <= a < self.zone:
            for payload, value in self.base._ring_candidates(a):
                cands.append(((RING << CLASS_SHIFT) | payload, value))
            for payload, value in A21_FIX._ring_candidates(a):
                cands.append(((2 << CLASS_SHIFT) | payload, value))
        return cands

    def encode_frac(self, x, negative_zero: bool = False) -> int:
        if isinstance(x, float) and not math.isfinite(x):
            return CANON_NAN if x != x else ((SIGN if x < 0 else 0) | CANON_INF)
        if isinstance(x, float) and x == 0.0:
            negative_zero = negative_zero or math.copysign(1.0, x) < 0
        a0 = _frac(x)
        sign = SIGN if (a0 < 0 or (a0 == 0 and negative_zero)) else 0
        a = abs(a0)
        if a == 0:
            return sign
        cands = self._candidates(a)
        if not cands:
            return sign | CANON_INF
        best = min(cands, key=lambda cv: (abs(cv[1] - a), (cv[0] >> CLASS_SHIFT) & 3, cv[0]))
        return sign | best[0]

    def decode_frac(self, code: int):
        code &= 0xFFFFFFFF
        sign = -1 if code & SIGN else 1
        cls = (code >> CLASS_SHIFT) & 3
        payload = code & ((1 << CLASS_SHIFT) - 1)
        if cls == NAN:                                     # 11
            return math.nan
        if cls == 2:                                       # 10: uniform ring, payload 0 = inf
            if payload == 0:
                return sign * math.inf
            return sign * A21_FIX.decode_frac(payload)     # payload carries class 00
        if cls == BODY:                                    # 01
            return sign * self.base.decode_frac(payload | (BODY << CLASS_SHIFT))
        return self.base.decode_frac(code)                 # 00: hull ring (sign is in the code)

    def decode_f64(self, code: int) -> float:
        v = self.decode_frac(code)
        return float(v)

    def quantize(self, x):
        import numpy as np
        arr = np.asarray(x, dtype=np.float64)
        flat = arr.ravel()
        out = np.array([self.decode_f64(self.encode_frac(float(v))) for v in flat], dtype=np.float64)
        return out.reshape(arr.shape) if arr.ndim else out[0]

    def roundtrip(self, x):
        return self.decode_frac(self.encode_frac(x))

"""BZT-X format layer: every number format compared in this project.

Sources
-------
* binary16/32/64, bfloat16, FP8 (E4M3 / E5M2) — IEEE 754-2019 and OCP OFP8 layouts.
* posit16/32, es = 2 — Posit Standard 2022 (reference scalar encoder in `bench.formats`).
* BZT-R32 — 1 hull bit + binary32 exponent/mantissa of d = min(x, 1-x), domain [0,1].
* takum32/64 (logarithmic) and linear takum — Laslo Hunhold, arXiv:2408.10594,
  Definition 1 (logarithmic) and Definition 2 (linear). Layout S(1) D(1) R(3) C(r) M(p),
  r = uint(~R) if D=0 else uint(R), p = n - r - 5,
  c = -2^(r+1)+1+uint(C) if D=0 else 2^r-1+uint(C),
  log value = (-1)^S sqrt(e)^l, l = (-1)^S (c+m), m = 2^-p uint(M);
  linear value = [(1-3S) + f] 2^e, e = (-1)^S (c+S).
"""
from __future__ import annotations

import math

import numpy as np

from bench.formats import (bzt32_decode, bzt32_encode, bzt32_roundtrip,
                           f32_roundtrip, f64_roundtrip, posit16_roundtrip,
                           posit32_roundtrip)

F32 = np.float32
U32 = np.uint32


# --------------------------------------------------------------- IEEE-754 helpers

def fp16_roundtrip(x) -> np.ndarray:
    return np.asarray(x, dtype=np.float64).astype(np.float16).astype(np.float64)


def bf16_roundtrip(x) -> np.ndarray:
    """binary32 truncated to bfloat16 with round-to-nearest-even."""
    a = np.asarray(x, dtype=np.float64).astype(F32)
    u = a.view(U32).astype(np.uint64)
    lsb = (u >> np.uint64(16)) & np.uint64(1)
    u2 = (u + np.uint64(0x7FFF) + lsb) & np.uint64(0xFFFF0000)
    return u2.astype(U32).view(F32).astype(np.float64)


def _fp8_bits(x: float, mbits: int, bias: int, max_finite: int) -> int:
    if x != x:
        return 0x7F
    sign = 0x80 if x < 0 else 0
    a = abs(float(x))
    if a == 0.0:
        return sign
    emin = 1 - bias
    m = a / (2.0 ** emin)
    if m < 1.0:                                    # subnormal
        qi = int(m * (1 << mbits) + 0.5)
        return sign | min(qi, 1 << mbits)
    e = math.floor(math.log2(a))
    frac = a / (2.0 ** e) - 1.0
    q = frac * (1 << mbits)
    qi = int(q)
    if q - qi > 0.5 or (q - qi == 0.5 and (qi & 1)):
        qi += 1
    if qi == (1 << mbits):
        qi = 0
        e += 1
    code = ((e + bias) << mbits) | qi
    return sign | min(code, max_finite)


def _fp8_value(code: int, mbits: int, bias: int) -> float:
    sign = -1.0 if code & 0x80 else 1.0
    body = code & 0x7F
    exp = body >> mbits
    frac = body & ((1 << mbits) - 1)
    if exp == 0:
        val = (frac / (1 << mbits)) * (2.0 ** (1 - bias))
    else:
        val = (1.0 + frac / (1 << mbits)) * (2.0 ** (exp - bias))
    return sign * val


def fp8_e4m3_roundtrip(x) -> np.ndarray:
    a = np.asarray(x, dtype=np.float64)
    return np.array([_fp8_value(_fp8_bits(v, 3, 7, 0x7E), 3, 7) for v in a],
                    dtype=np.float64)


def fp8_e5m2_roundtrip(x) -> np.ndarray:
    a = np.asarray(x, dtype=np.float64)
    return np.array([_fp8_value(_fp8_bits(v, 2, 15, 0x7B), 2, 15) for v in a],
                    dtype=np.float64)


# --------------------------------------------------------------- takum

def _takum_fields(c: int) -> tuple[int, int]:
    """characteristic c -> (D, r, uint(C)); inverse of Definition 1 eq. (2)."""
    if c >= 0:
        r = 0
        while not (2 ** r - 1 <= c <= 2 ** (r + 1) - 2):
            r += 1
        return 1, r, c - (2 ** r - 1)
    ac = -c
    r = 0
    while not (2 ** r <= ac <= 2 ** (r + 1) - 1):
        r += 1
    return 0, r, c + 2 ** (r + 1) - 1


def _takum_char(D: int, r: int, cu: int) -> int:
    return (2 ** r - 1 + cu) if D else (-2 ** (r + 1) + 1 + cu)


def takum_encode(x: float, nbits: int = 32) -> int:
    """Logarithmic takum code (Definition 1)."""
    v = float(x)
    if v != v:
        return 1 << (nbits - 1)
    sign = 1 if v < 0 else 0
    a = abs(v)
    top = (1 << (nbits - 1)) - 1
    if a == 0.0:
        return 0
    ell = 2.0 * math.log(a)                        # |tau| = sqrt(e)^ell
    if abs(ell) >= 255.0:
        return (sign << (nbits - 1)) | top
    if ell == 0.0:
        return (sign << (nbits - 1)) | (1 << (nbits - 2))
    D = 1 if ell > 0 else 0
    L = abs(ell)
    c = math.floor(L) if D else -math.ceil(L)
    if not (-255 <= c <= 254):
        return (sign << (nbits - 1)) | top
    m = (L - c) if D else (-L - c)         # l = c + m, m in [0,1)
    for _ in range(6):
        D = 1 if c >= 0 else 0             # a carry can cross zero and flip the side
        _, r, cu = _takum_fields(c)
        p = nbits - r - 5
        if p < 0:
            return (sign << (nbits - 1)) | top
        q = m * (1 << p)
        qi = int(q)
        if q - qi > 0.5 or (q - qi == 0.5 and (qi & 1)):
            qi += 1
        if qi >= (1 << p):                         # carry: l = c + m -> c + 1
            c += 1
            m = 0.0
            continue
        code = sign << (nbits - 1)
        code |= D << (nbits - 2)
        code |= (r if D else (~r & 0x7)) << (nbits - 5)
        code |= cu << p
        code |= qi
        return code
    return (sign << (nbits - 1)) | top


def takum_decode(code: int, nbits: int = 32) -> float:
    code &= (1 << nbits) - 1
    if code == (1 << (nbits - 1)):
        return float("nan")
    sign = -1.0 if code >> (nbits - 1) else 1.0
    if (code & ((1 << (nbits - 1)) - 1)) == 0:
        return 0.0
    D = (code >> (nbits - 2)) & 1
    R = (code >> (nbits - 5)) & 0x7
    r = R if D else (~R & 0x7)
    p = nbits - r - 5
    if p < 0:
        return float("nan")
    cu = (code >> p) & ((1 << r) - 1) if r else 0
    M = code & ((1 << p) - 1) if p else 0
    c = _takum_char(D, r, cu)
    m = M / (1 << p) if p else 0.0
    return sign * math.exp(0.5 * (c + m))


def linear_takum_encode(x: float, nbits: int = 32) -> int:
    """Linear takum (Definition 2)."""
    v = float(x)
    if v != v:
        return 1 << (nbits - 1)
    sign = 1 if v < 0 else 0
    a = abs(v)
    top = (1 << (nbits - 1)) - 1
    if a == 0.0:
        return 0
    if sign == 0:
        c = math.floor(math.log2(a))
        f = a / (2.0 ** c) - 1.0
    else:
        c = math.ceil(-math.log2(a)) - 1
        f = 2.0 - a * (2.0 ** (c + 1))
    if not (-255 <= c <= 254):
        return (sign << (nbits - 1)) | top
    for _ in range(4):
        _, r, cu = _takum_fields(c)
        p = nbits - r - 5
        if p < 0:
            return (sign << (nbits - 1)) | top
        q = f * (1 << p)
        qi = int(q)
        if q - qi > 0.5 or (q - qi == 0.5 and (qi & 1)):
            qi += 1
        if qi >= (1 << p):
            c += 1
            f = 0.0
            continue
        code = sign << (nbits - 1)
        if c >= 0:
            code |= 1 << (nbits - 2)
        code |= (r if c >= 0 else (~r & 0x7)) << (nbits - 5)
        code |= cu << p
        code |= qi
        return code
    return (sign << (nbits - 1)) | top


def linear_takum_decode(code: int, nbits: int = 32) -> float:
    code &= (1 << nbits) - 1
    if code == (1 << (nbits - 1)):
        return float("nan")
    S = (code >> (nbits - 1)) & 1
    if (code & ((1 << (nbits - 1)) - 1)) == 0:
        return 0.0
    D = (code >> (nbits - 2)) & 1
    R = (code >> (nbits - 5)) & 0x7
    r = R if D else (~R & 0x7)
    p = nbits - r - 5
    if p < 0:
        return float("nan")
    cu = (code >> p) & ((1 << r) - 1) if r else 0
    M = code & ((1 << p) - 1) if p else 0
    c = _takum_char(D, r, cu)
    f = M / (1 << p) if p else 0.0
    e = -(c + 1) if S else c
    return ((1 - 3 * S) + f) * (2.0 ** e)


def takum32_roundtrip(x) -> np.ndarray:
    return np.array([takum_decode(takum_encode(v, 32), 32)
                     for v in np.asarray(x, dtype=np.float64)], dtype=np.float64)


def takum64_roundtrip(x) -> np.ndarray:
    return np.array([takum_decode(takum_encode(v, 64), 64)
                     for v in np.asarray(x, dtype=np.float64)], dtype=np.float64)


def lin_takum32_roundtrip(x) -> np.ndarray:
    return np.array([linear_takum_decode(linear_takum_encode(v, 32), 32)
                     for v in np.asarray(x, dtype=np.float64)], dtype=np.float64)


# name -> (roundtrip, bytes per value, family)
FORMATS = {
    "float64": (f64_roundtrip, 8, "ieee"),
    "float32": (f32_roundtrip, 4, "ieee"),
    "float16": (fp16_roundtrip, 2, "ieee"),
    "bfloat16": (bf16_roundtrip, 2, "ieee"),
    "fp8_e4m3": (fp8_e4m3_roundtrip, 1, "ieee"),
    "fp8_e5m2": (fp8_e5m2_roundtrip, 1, "ieee"),
    "posit32": (posit32_roundtrip, 4, "posit"),
    "posit16": (posit16_roundtrip, 2, "posit"),
    "takum32": (takum32_roundtrip, 4, "takum"),
    "takum64": (takum64_roundtrip, 8, "takum"),
    "lin_takum32": (lin_takum32_roundtrip, 4, "takum"),
    "bzt32": (bzt32_roundtrip, 4, "bzt"),
}

# cheap enough for 10^6-element sweeps
FAST = {"float64", "float32", "float16", "bfloat16", "bzt32"}


# --------------------------------------------------------------- ordered twin

def bzt32_encode_ordered(x) -> np.ndarray:
    """BZT-R32 with a monotone integer key.

    `bzt32_encode` stores bits32(d) on the far side, so the code decreases as x
    grows past 0.5 and cannot be used as a sort key. Here the far side stores the
    complement, which makes the uint32 order identical to the value order.
    """
    x = np.asarray(x, dtype=np.float64)
    if np.any(~np.isfinite(x)) or np.any(x < 0) or np.any(x > 1):
        raise ValueError("BZT-R32 domain is [0,1]")
    side = x > 0.5
    d = np.where(side, 1.0 - x, x).astype(np.float32)
    bits = d.view(np.uint32) & np.uint32(0x7FFFFFFF)
    bits = np.where(side, (~bits) & np.uint32(0x7FFFFFFF), bits).astype(np.uint32)
    return (side.astype(np.uint32) << np.uint32(31)) | bits


def bzt32_decode_ordered(code) -> np.ndarray:
    code = np.asarray(code, dtype=np.uint32)
    side = (code >> np.uint32(31)).astype(bool)
    bits = code & np.uint32(0x7FFFFFFF)
    bits = np.where(side, (~bits) & np.uint32(0x7FFFFFFF), bits).astype(np.uint32)
    d = bits.view(np.float32).astype(np.float64)
    return np.where(side, 1.0 - d, d)

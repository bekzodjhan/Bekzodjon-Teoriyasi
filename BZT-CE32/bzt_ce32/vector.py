"""Vectorised quantisers (numpy) used by the ML and speed benchmarks.

The scalar `Fraction` path in `p24.py` / `a21.py` is the normative implementation; this
module must agree with it exactly on every input. `tests/test_vector_agreement.py` checks
that on random, boundary and adversarial samples. The vectorised path exists only so that
1e6-element workloads finish in seconds.
"""
from __future__ import annotations

import numpy as np


def q_p24(x):
    return np.asarray(x, dtype=np.float64).astype(np.float32).astype(np.float64)


def q_q1616(x):
    a = np.rint(np.asarray(x, dtype=np.float64) * 65536.0) / 65536.0
    return np.clip(a, -32768.0, 32767.9999847412109375)


def q_a21(x, fmt):
    """Vectorised BODY/RING quantiser for an AdaptiveFormat (fix or hull_flt grid)."""
    x = np.asarray(x, dtype=np.float64)
    a = np.abs(x)
    with np.errstate(invalid="ignore", over="ignore", divide="ignore"):
        bias, M, N, F = fmt.bias, fmt.M, fmt.N, fmt.F
        zone = float(1 << N)

        # ---- BODY ---------------------------------------------------------
        mant, ex = np.frexp(a)                     # a = mant * 2^ex, mant in [0.5,1)
        k = ex - 1
        sig = mant * 2.0                           # [1,2)
        frac = np.rint((sig - 1.0) * float(1 << M))
        carry = frac >= float(1 << M)
        frac = np.where(carry, 0.0, frac)
        kb = np.where(carry, k + 1.0, k.astype(np.float64))
        body = np.ldexp(1.0 + frac / float(1 << M), kb.astype(np.int64))
        sub = k < (1 - bias)
        msub = np.rint(a * float(2 ** (bias - 1 + M)))
        msub = np.minimum(msub, float((1 << M) - 1))
        sub_val = msub * float(2.0 ** (1 - bias - M))
        body = np.where(sub, sub_val, body)
        body = np.where(kb > bias, np.inf, body)

        # ---- RING ---------------------------------------------------------
        n = np.floor(a)
        u = a - n
        if fmt.grid == "fix":
            r = np.rint(u * float(1 << F))
            carryr = r >= float(1 << F)
            r = np.where(carryr, 0.0, r)
            n = np.where(carryr, n + 1.0, n)
            uhat = r / float(1 << F)
        else:
            K = F - 1
            m2 = K - fmt.hull_s
            S = 1 << fmt.hull_s
            d = np.minimum(u, 1.0 - u)
            side = u > 0.5
            with np.errstate(divide="ignore"):
                g = -np.floor(np.log2(np.where(d > 0, d, 1.0))) - 2.0
            g = np.where(d >= 0.5, 0.0, g)
            too_small = g > float(S - 1)
            g = np.clip(g, 0.0, float(S - 1))
            m = np.rint((d * np.exp2(g + 2.0) - 1.0) * float(1 << m2))
            m = np.where(too_small, 0.0, m)
            carrym = m >= float(1 << m2)
            m = np.where(carrym, 0.0, m)
            g = np.where(carrym, g - 1.0, g)
            g = np.clip(g, 0.0, float(S - 1))
            dd = np.exp2(-(g + 2.0)) * (1.0 + m / float(1 << m2))
            uhat = np.where(side, 1.0 - dd, dd)
            uhat = np.where(u == 0.0, 0.0, uhat)
        ring = n + uhat

        # ---- class selection (same rule as the scalar path) ----------------
        in_zone = (a >= 1.0) & (a < zone)
        ring_ok = in_zone & (n < zone)
        take_body = ring_ok & (np.abs(a - body) < np.abs(a - ring))
        out = np.where(ring_ok, np.where(take_body, body, ring), body)

    out = np.where(a == 0.0, np.copysign(0.0, x), out)
    out = np.where(np.isinf(x), x, out)
    out = np.where(np.isnan(x), np.nan, out)
    return np.copysign(out, x)


def q_posit32(x):
    """Vectorised posit32 es=2 quantiser (reference for ML workloads only)."""
    x = np.asarray(x, dtype=np.float64)
    sign = np.signbit(x)
    a = np.abs(x)
    with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
        good = np.isfinite(a) & (a > 0)
        K = np.zeros_like(a)
        K[good] = np.floor(np.log2(a[good]))
        k = np.floor_divide(K, 4.0)
        reglen = np.where(k >= 0, k + 2.0, -k + 1.0)
        fb = 31.0 - reglen - 2.0
        e = K - 4.0 * k
        safe = np.where(good, a, 1.0)
        v = safe / np.exp2(K)
        fbb = np.clip(fb, 0.0, 60.0)
        f = np.rint((v - 1.0) * np.exp2(fbb))
        carry = f >= np.exp2(fbb)
        f = np.where(carry, 0.0, f)
        e = np.where(carry, e + 1.0, e)
        k2 = np.where(e >= 4.0, k + 1.0, k)
        e = np.where(e >= 4.0, e - 4.0, e)
        out = np.exp2(4.0 * k2 + e) * (1.0 + f / np.exp2(fbb))
        out = np.where(fb < 0, np.inf, out)
        out = np.where(np.isinf(a), np.inf, out)
        out = np.where(a == 0.0, 0.0, out)
        out = np.where(np.isnan(a), np.nan, out)
    return np.copysign(out, x)


QUANTISERS = {
    "float64": lambda x: np.asarray(x, dtype=np.float64),
    "p24": q_p24,
    "q16.16": q_q1616,
    "posit32_es2": q_posit32,
}

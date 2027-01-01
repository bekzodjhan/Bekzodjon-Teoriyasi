"""Position predicted from the already-decoded velocity (same error bound as BZT-P).

dq[i] ~ a*(v[i] + v[i-1]) + b*(v[i] - v[i-1]),  a and b fitted by least squares.
Only the integer residual is stored. The decoder repeats the same float
operations on the same decoded velocity, so the integers match exactly.
(Assumes encoder and decoder run on IEEE-754 doubles with the same NumPy.)
"""
import struct

import numpy as np

from bztp.codec import decode, encode

PRE = struct.Struct("<4sdddI")    # magic, base, step, a, b-follows length
TAIL = struct.Struct("<dI")       # b, velocity blob length
MAGIC = b"BZPV"


def _features(v):
    prev = np.concatenate([v[:1], v[:-1]])
    return v + prev, v - prev


def _integrate(v, a, b):
    s, d = _features(v)
    inc = np.rint(a * s + b * d)
    inc[0] = 0
    if not np.all(np.abs(inc) < 2.0 ** 52):
        raise ValueError("predictor out of range")
    return np.cumsum(inc.astype(np.int64))


def encode_pair(p, v, tol, vscale=1.0, **kw):
    """p, v: finite 1-D position and velocity of one axis."""
    vblob = encode(v, tol * vscale, **kw)
    vd = decode(vblob)
    eb = tol * float(np.ptp(p))
    step = 2.0 * eb * (1 - 2.0 ** -20)
    base = float(p[0])
    q = np.rint((p - base) / step).astype(np.int64)
    s, d = _features(vd)
    m = np.stack([s[1:], d[1:]], axis=1)
    a, b = np.linalg.lstsq(m, np.diff(q).astype(np.float64), rcond=None)[0]
    r = q - _integrate(vd, a, b)
    rblob = encode(r.view(np.float64), 0.0, **kw)
    return PRE.pack(MAGIC, base, step, a, len(rblob)) + TAIL.pack(b, len(vblob)) + vblob + rblob


def decode_pair(blob):
    magic, base, step, a, nr = PRE.unpack_from(blob)
    b, nv = TAIL.unpack_from(blob, PRE.size)
    start = PRE.size + TAIL.size
    if magic != MAGIC or len(blob) != start + nv + nr:
        raise ValueError("not a BZPV stream")
    v = decode(blob[start:start + nv])
    r = decode(blob[start + nv:]).view(np.int64)
    return base + (r + _integrate(v, a, b)).astype(np.float64) * step, v

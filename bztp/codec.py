"""BZT-P: block-wise predictive codec for numeric time series.

Built from known methods (error-bounded quantisation as in the SZ family, fixed
finite-difference predictors as in FLAC/Gorilla-type coders, byte/bit shuffle as
in Blosc, zstd/LZMA entropy coding). No novelty is claimed.

tol > 0 : every finite value is restored within tol * (max - min); NaN/inf are exact.
tol = 0 : bit-exact.
Each block is independent (random access) and protected by CRC32.
"""
from __future__ import annotations

import lzma
import math
import struct
import zlib

import numpy as np
import zstandard

MAGIC = b"BZP1"
HEAD = struct.Struct("<4sQIdB")   # magic, n, block, absolute bound, backend
BLK = struct.Struct("<II")        # payload length, crc32
META = struct.Struct("<BBBBdqI")  # mode, order, width, bitplanes, base, first, n_special
MAX_ORDER = 5
BACKENDS = ("zstd", "lzma")


def _pack(raw: bytes, backend: str, level: int) -> bytes:
    if backend == "zstd":
        return zstandard.ZstdCompressor(level=level).compress(raw)
    return lzma.compress(raw, preset=6)


def _unpack(buf: bytes, backend: str, size: int) -> bytes:
    if backend == "zstd":
        out = zstandard.ZstdDecompressor().decompress(buf, max_output_size=size + 1)
    else:
        d = lzma.LZMADecompressor()
        out = d.decompress(buf, max_length=size + 1)
    if len(out) != size:
        raise ValueError("corrupt block: wrong length")
    return out


def _shuffle(z: np.ndarray, width: int, bits: bool) -> bytes:
    planes = z.astype("<u8").view(np.uint8).reshape(-1, 8)[:, :width]
    if not bits:
        return planes.T.tobytes()
    return np.packbits(np.unpackbits(planes, axis=1, bitorder="little").T).tobytes()


def _unshuffle(raw: bytes, n: int, width: int, bits: bool) -> np.ndarray:
    full = np.zeros((n, 8), np.uint8)
    a = np.frombuffer(raw, np.uint8)
    if bits:
        m = np.unpackbits(a, count=n * width * 8).reshape(width * 8, n).T
        full[:, :width] = np.packbits(m, axis=1, bitorder="little")
    else:
        full[:, :width] = a.reshape(width, n).T
    return full.view("<u8").ravel()


def _predict(q: np.ndarray):
    """Pick the difference order with the smallest estimated code length."""
    best, d = None, q
    for k in range(MAX_ORDER + 1):
        z = ((d << 1) ^ (d >> 63)).view(np.uint64)
        cost = float(np.log2(z.astype(np.float64) + 1.0).sum())
        if best is None or cost < best[0]:
            best = (cost, k, z)
        d = np.diff(d, prepend=np.int64(0))   # int64 wrap-around is exact
    return best[1], best[2]


def _encode_block(x: np.ndarray, eb: float, backend: str, level: int) -> bytes:
    n = x.size
    mode, base, special = 0, 0.0, b""
    q = None
    if eb > 0:
        finite = np.isfinite(x)
        if finite.any():
            v = x[finite]
            base = float(v[0])
            step = 2.0 * eb * (1 - 2.0 ** -20)
            with np.errstate(over="ignore", invalid="ignore"):
                s = np.rint((v - base) / step)
            if np.all(np.abs(s) < 2.0 ** 52) and np.all(np.abs(base + s * step - v) <= eb):
                filled = np.zeros(n)
                filled[finite] = s
                idx = np.maximum.accumulate(np.where(finite, np.arange(n), 0))
                q, mode = filled[idx].astype(np.int64), 1
                pos = np.flatnonzero(~finite)
                special = pos.astype("<u4").tobytes() + x[pos].astype("<f8").tobytes()
    if q is None:                      # exact path: work on the IEEE bit patterns
        q = x.astype("<f8").view(np.int64)
    first = int(q[0])
    q = q - q[0]
    order, z = _predict(q)
    width = max(1, (int(z.max()).bit_length() + 7) // 8)
    fast = zstandard.ZstdCompressor(level=1)
    cand = [(b, _shuffle(z, width, b)) for b in (False, True)]
    bits, raw = min(cand, key=lambda c: len(fast.compress(c[1])))
    n_special = len(special) // 12
    meta = META.pack(mode, order, width, int(bits), base, first, n_special)
    return meta + _pack(raw + special, backend, level)


def _decode_block(p: bytes, n: int, eb: float, backend: str) -> np.ndarray:
    mode, order, width, bits, base, first, n_special = META.unpack_from(p)
    if mode > 1 or order > MAX_ORDER or not 1 <= width <= 8 or n_special > n:
        raise ValueError("corrupt block: bad header")
    body = (n * width * 8 + 7) // 8 if bits else n * width
    raw = _unpack(p[META.size:], backend, body + 12 * n_special)
    z = _unshuffle(raw[:body], n, width, bool(bits))
    q = (z >> np.uint64(1)).view(np.int64) ^ -((z & np.uint64(1)).view(np.int64))
    for _ in range(order):
        q = np.cumsum(q)
    q = q + np.int64(first)
    if mode == 0:
        return q.view("<f8").copy()
    out = base + q.astype(np.float64) * (2.0 * eb * (1 - 2.0 ** -20))
    if n_special:
        pos = np.frombuffer(raw, "<u4", n_special, body)
        if pos.max() >= n:
            raise ValueError("corrupt block: bad position")
        out[pos] = np.frombuffer(raw, "<f8", n_special, body + 4 * n_special)
    return out


def encode(x, tol: float = 0.0, *, block: int = 65536, backend: str = "lzma",
           level: int = 9) -> bytes:
    x = np.ascontiguousarray(x, dtype=np.float64).ravel()
    if not (np.isfinite(tol) and tol >= 0):
        raise ValueError("tol must be finite and >= 0")
    if not 1 <= block <= 1 << 24:
        raise ValueError("block must be in 1..2**24")
    # The scale rule, stated instead of silenced: an empty block, a block whose finite range
    # does not fit a float64 (hi - lo overflows), a constant block, or a range so tiny that the
    # tolerance would be denormal all mean "store the block exactly" (eb = 0).
    finite = x[np.isfinite(x)]
    eb = 0.0
    if finite.size and tol > 0:
        span = float(finite.max()) - float(finite.min())
        if math.isfinite(span) and tol * span >= 1e-290:
            eb = tol * span
            if not math.isfinite(eb):
                eb = 0.0
    out = bytearray(HEAD.pack(MAGIC, x.size, block, eb, BACKENDS.index(backend)))
    out += struct.pack("<I", zlib.crc32(bytes(out)))
    for i in range(0, x.size, block):
        p = _encode_block(x[i:i + block], eb, backend, level)
        out += BLK.pack(len(p), zlib.crc32(p)) + p
    return bytes(out)


def _header(blob: bytes):
    start = HEAD.size + 4
    if len(blob) < start or blob[:4] != MAGIC:
        raise ValueError("not a BZT-P stream")
    if zlib.crc32(blob[:HEAD.size]) != struct.unpack_from("<I", blob, HEAD.size)[0]:
        raise ValueError("corrupt header")
    _, n, block, eb, b = HEAD.unpack_from(blob)
    return n, block, eb, BACKENDS[b], start


def decode(blob: bytes, only_block: int | None = None) -> np.ndarray:
    """Decode everything, or just one block without touching the others."""
    n, block, eb, backend, pos = _header(blob)
    count = (n + block - 1) // block
    if only_block is not None and not 0 <= only_block < count:
        raise IndexError("no such block")
    parts = []
    for i in range(count):
        if pos + BLK.size > len(blob):
            raise ValueError("truncated stream")
        size, crc = BLK.unpack_from(blob, pos)
        pos += BLK.size
        if only_block is None or i == only_block:
            p = blob[pos:pos + size]
            if len(p) != size or zlib.crc32(p) != crc:
                raise ValueError(f"block {i} is corrupt or truncated")
            parts.append(_decode_block(p, min(block, n - i * block), eb, backend))
            if only_block is not None:
                return parts[0]
        pos += size
    if pos != len(blob):
        raise ValueError("trailing bytes")
    return np.concatenate(parts) if parts else np.zeros(0)

"""BZT-2L-P: the same taper, applied to Lorenzo residuals instead of to the values.

Why this exists. In `bztx/rivals.py` the two-layer taper loses to SZ3 by more than an order
of magnitude on smooth orbital channels (6.3x against 157x on ISS.X at 1 %), and the reason
is structural, not a tuning artefact: BZT-2L stores each value on a block-relative grid, so
a smooth 10-bit channel costs ~10 bits per value no matter how predictable it is. SZ3
predicts first and then quantises the *residual*, where the same 1 % bound costs ~0.4 bits.

So the fix is one stage, not a rewrite:

    p_i  = 2*x̂_{i-1} - x̂_{i-2}          (Lorenzo, second order; first order is a delta)
    r_i  = x_i - p_i
    q_i  = round(r_i / step),  step = 2 * tol * span
    x̂_i  = p_i + q_i * step

The guarantee is pointwise and does not accumulate, because the decoder uses the same p:

    |x̂_i - x_i| = |q_i*step - r_i| <= step/2 = tol*span                      (1)

The integer stream q is then packed block-wise (min, width, raw bits) and the whole thing is
handed to an entropy backend, which is exactly what the taper does to values — the two-layer
idea survives, it just moves to the layer where the information is.

    python3 -m bztx.predictive --self-test     # (1) on random walks and real channels
"""
from __future__ import annotations

import struct

import numpy as np

MAGIC = b"BZTP"
VERSION = 1
HEADER = struct.Struct("<4sHBBIdQ")          # magic, version, order, wrapper, block, bound, n
ORDERS = (1, 2)
BLOCKS = (256, 1024, 4096)


# ------------------------------------------------------------------ bit packing

def _pack_block(q: np.ndarray, block: int) -> bytes:
    out = bytearray()
    for s in range(0, q.size, block):
        b = q[s:s + block]
        lo = int(b.min())
        width = max(1, int(int(b.max()) - lo).bit_length())
        out += np.array([lo, width], dtype="<i8").tobytes()
        v = (b - lo).astype(np.uint64)
        shifts = np.arange(width - 1, -1, -1, dtype=np.uint64)
        bits = ((v[:, None] >> shifts) & np.uint64(1)).astype(np.uint8)
        out += np.packbits(bits.reshape(-1)).tobytes()
    return bytes(out)


def _unpack_block(blob: bytes, n: int, block: int) -> np.ndarray:
    q = np.empty(n, dtype=np.int64)
    pos = 0
    for s in range(0, n, block):
        count = min(block, n - s)
        lo, width = struct.unpack_from("<qq", blob, pos)
        pos += 16
        nbytes = (count * width + 7) // 8
        bits = np.unpackbits(np.frombuffer(blob[pos:pos + nbytes], dtype=np.uint8))
        pos += nbytes
        bits = bits[:count * width].reshape(count, width).astype(np.uint64)
        v = np.zeros(count, dtype=np.uint64)
        for k in range(width):
            v = (v << np.uint64(1)) | bits[:, k]
        q[s:s + count] = v.astype(np.int64) + np.int64(lo)   # lo may be negative
    return q


# ------------------------------------------------------------------ core codec

def quantise(x: np.ndarray, order: int, step: float) -> tuple[np.ndarray, np.ndarray]:
    """Return (q, x_hat). x_hat is what the decoder will rebuild, bit for bit."""
    x = np.asarray(x, dtype=np.float64)
    n = x.size
    q = np.zeros(n, dtype=np.int64)
    xh = np.empty(n, dtype=np.float64)
    if n == 0:
        return q, xh
    # The first value is quantised on the same grid as everything else: the decoder rebuilds
    # it as q[0]*step, so storing x[0] verbatim would give the two sides different history.
    q[0] = int(round(x[0] / step))
    xh[0] = q[0] * step
    if n > 1:
        q[1] = int(round((x[1] - xh[0]) / step))
        xh[1] = xh[0] + q[1] * step
    for i in range(2, n):
        p = xh[i - 1] if order == 1 else 2.0 * xh[i - 1] - xh[i - 2]
        q[i] = int(round((x[i] - p) / step))
        xh[i] = p + q[i] * step
    return q, xh


def reconstruct(q: np.ndarray, order: int, step: float, n: int) -> np.ndarray:
    xh = np.empty(n, dtype=np.float64)
    if n == 0:
        return xh
    xh[0] = q[0] * step
    if n > 1:
        xh[1] = xh[0] + q[1] * step            # matches quantise(): the second sample is a delta
    for i in range(2, n):
        p = xh[i - 1] if order == 1 else 2.0 * xh[i - 1] - xh[i - 2]
        xh[i] = p + q[i] * step
    return xh


def _wrappers() -> dict:
    """name -> (compress, decompress, id). The id travels in the header, so a stream is
    self-describing: `decode` must not guess which backend produced the body."""
    import lzma

    out = {"lzma9": (lambda b: lzma.compress(b, preset=9), lzma.decompress, 0)}
    try:
        import brotli

        out["brotli11"] = (brotli.compress, brotli.decompress, 1)
    except ImportError:
        pass
    try:
        import zstandard as zstd

        cctx = zstd.ZstdCompressor(level=22)
        dctx = zstd.ZstdDecompressor()
        out["zstd22"] = (cctx.compress, lambda b: dctx.decompress(b, max_output_size=1 << 30), 2)
    except ImportError:
        pass
    return out


def encode(x: np.ndarray, rel_tol: float, *, orders=ORDERS, blocks=BLOCKS) -> tuple[bytes, dict]:
    """Smallest stream that meets rel_tol of the span, searching predictor, block, wrapper."""
    x = np.asarray(x, dtype=np.float64)
    span = float(np.ptp(x)) or 1.0
    bound = rel_tol * span
    step = 2.0 * bound
    best: tuple[int, bytes, dict] | None = None
    for order in orders:
        q, xh = quantise(x, order, step)
        err = float(np.max(np.abs(xh - x))) if x.size else 0.0
        if err > bound * (1 + 1e-9):
            continue                      # cannot happen by (1); kept as a guard
        for block in blocks:
            packed = _pack_block(q, block)
            for wname, (wrap, _unwrap, wid) in _wrappers().items():
                blob = wrap(packed)
                head = HEADER.pack(MAGIC, VERSION, order, wid, block, bound, q.size)
                cand = len(blob) + len(head)
                if best is None or cand < best[0]:
                    best = (cand, blob, {"order": order, "block": block, "wrapper": wname,
                                         "wrapper_id": wid, "bound": bound, "step": step,
                                         "max_err": err, "packed_bytes": len(packed)})
    if best is None:
        raise ValueError("no predictor met the bound")
    _, blob, info = best
    head = HEADER.pack(MAGIC, VERSION, info["order"], info["wrapper_id"], info["block"],
                       info["bound"], int(x.size))
    return head + blob, info


def decode(blob: bytes) -> tuple[np.ndarray, dict]:
    if len(blob) < HEADER.size:
        raise ValueError("stream is shorter than a BZTP header")
    magic, version, order, wrapper_id, block, bound, n = HEADER.unpack_from(blob, 0)
    if magic != MAGIC or version != VERSION:
        raise ValueError("not a BZTP stream")
    wrappers = {wid: (name, unwrap) for name, (_c, unwrap, wid) in _wrappers().items()}
    if wrapper_id not in wrappers:
        raise ValueError(f"stream needs a backend this machine lacks (id {wrapper_id})")
    name, unwrap = wrappers[wrapper_id]
    q = _unpack_block(unwrap(blob[HEADER.size:]), n, block)
    xh = reconstruct(q, order, 2.0 * bound, n)
    return xh, {"order": order, "block": block, "bound": bound, "step": 2.0 * bound,
                "wrapper": name}


def self_test() -> int:
    """(1) checked on a random walk, a sinusoid and a real ISS channel."""
    rng_free = np.linspace(0.0, 1.0, 2001)
    cases = {
        "linear": rng_free,
        "sinusoid": np.sin(rng_free * 40.0),
        "step+noise": np.cumsum(np.sin(rng_free * 200.0)) / 10.0,
    }
    from bztx.orbital import load

    cases["ISS.X"] = load("ISS")["X"]
    bad = 0
    for name, x in cases.items():
        span = float(np.ptp(x)) or 1.0
        for tol in (1e-2, 1e-4, 1e-6):
            blob, info = encode(x, tol)
            rec, meta = decode(blob)
            err = float(np.max(np.abs(rec - x))) / span
            ok = err <= tol * (1 + 1e-6)
            bad += 0 if ok else 1
            print(f"  {name:<11} tol {tol:g}  ratio {x.nbytes / len(blob):8.2f}x  "
                  f"err {err * 100:8.5f} %  order {info['order']} block {info['block']:4d} "
                  f"{info['wrapper']:<9} {'ok' if ok else 'BOUND BROKEN'}")
    return bad


if __name__ == "__main__":
    import sys

    if "--self-test" in sys.argv:
        raise SystemExit(1 if self_test() else 0)
    print(__doc__)

"""BZT-Float: a lossless and a bounded-lossy codec for float64 arrays.

Two modes, two guarantees
-------------------------
* `encode_lossless` / `decode_lossless` — bit-exact. Gorilla-style XOR with the
  previous value, leading/trailing-zero packing, varint control bytes. Sign,
  NaN and Inf survive because the transform is on the raw bit pattern.
* `encode_lossy` / `decode_lossy` — block range + BZT-R32 hull code per value.
  Guaranteed bound: |x_hat - x| <= (hi - lo) * 2^-25 per block, because the hull
  keeps the residual with 24-bit relative precision and round-to-nearest halves
  it. The bound is returned by `decode_lossy` and checked by the tests.

Prior art: the XOR scheme is Gorilla (Pelkonen et al., VLDB 2015); the block
range is the MX idea; the hull is BZT-R32. Nothing here is claimed as new except
the combination and its measured behaviour.
"""
from __future__ import annotations

import struct
import zlib

import numpy as np

from bench.formats import bzt32_decode, bzt32_encode

MAGIC_L = b"BZFL"
MAGIC_Y = b"BZFY"
VERSION = 1
MAX_ITEMS = 1 << 28


# ------------------------------------------------------------------ varint

def _put_varint(out: bytearray, n: int):
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return


def _get_varint(buf: bytes, pos: int):
    value = shift = 0
    while True:
        if pos >= len(buf):
            raise ValueError("truncated varint")
        b = buf[pos]
        pos += 1
        value |= (b & 0x7F) << shift
        if not b & 0x80:
            return value, pos
        shift += 7
        if shift > 70:
            raise ValueError("varint too long")


# ------------------------------------------------------------------ lossless

def encode_lossless(values) -> bytes:
    x = np.asarray(values, dtype=np.float64).ravel()
    if x.size > MAX_ITEMS:
        raise ValueError("too many values")
    bits = x.view(np.uint64)
    payload = bytearray()
    out = payload
    prev = np.uint64(0)
    for v in bits:
        v = np.uint64(v)
        xor = np.uint64(v ^ prev)
        if xor == 0:
            out.append(0)                                   # repeat
        else:
            hi_idx = (int(xor).bit_length() - 1) // 8      # highest non-zero byte
            lead = 7 - hi_idx                              # leading zero bytes
            trail = 0
            while trail < 7 - lead and not (int(xor) >> (trail * 8)) & 0xFF:
                trail += 1
            nbytes = 8 - lead - trail
            out.append(1 + (lead << 3) + trail)              # 1..64
            out += int(xor).to_bytes(8, "big")[lead:8 - trail] if nbytes else b""
        prev = v
    head = bytearray(MAGIC_L) + struct.pack("!BQ", VERSION, x.size)
    head += struct.pack("!I", zlib.crc32(bytes(payload)) & 0xFFFFFFFF)
    return bytes(head) + bytes(payload)


def decode_lossless(blob: bytes) -> np.ndarray:
    blob = bytes(blob)
    if len(blob) < 17 or blob[:4] != MAGIC_L:
        raise ValueError("not a BZT-FL stream")
    version, count = struct.unpack_from("!BQ", blob, 4)
    if version != VERSION:
        raise ValueError("unsupported version")
    if count > MAX_ITEMS:
        raise ValueError("item count exceeds safety limit")
    (crc,) = struct.unpack_from("!I", blob, 13)
    if zlib.crc32(blob[17:]) & 0xFFFFFFFF != crc:
        raise ValueError("checksum mismatch")
    out = np.empty(count, dtype=np.uint64)
    prev = np.uint64(0)
    pos = 17
    for i in range(count):
        if pos >= len(blob):
            raise ValueError("truncated payload")
        ctrl = blob[pos]
        pos += 1
        if ctrl == 0:
            out[i] = prev
            continue
        ctrl -= 1
        lead, trail = ctrl >> 3, ctrl & 0x7
        nbytes = 8 - lead - trail
        if nbytes < 0 or pos + nbytes > len(blob):
            raise ValueError("malformed control byte")
        chunk = int.from_bytes(blob[pos:pos + nbytes], "big") if nbytes else 0
        pos += nbytes
        xor = chunk << (trail * 8)
        prev = np.uint64(int(prev) ^ xor)
        out[i] = prev
    return out.view(np.float64)


# ------------------------------------------------------------------ lossy

def encode_lossy(values, block: int = 1024) -> bytes:
    """Block range + BZT-R32 hull codes. Bound: (hi-lo)*2^-25 per block."""
    x = np.asarray(values, dtype=np.float64).ravel()
    if x.size > MAX_ITEMS:
        raise ValueError("too many values")
    if not np.all(np.isfinite(x)):
        raise ValueError("lossy mode needs finite values (use lossless for NaN/Inf)")
    n = x.size
    pad = (-n) % block
    xx = np.concatenate([x, np.repeat(x[-1:], pad)]) if pad else x
    b = xx.reshape(-1, block)
    lo = b.min(axis=1)
    hi = b.max(axis=1)
    rng = np.where(hi - lo > 0, hi - lo, 1.0)
    u = ((b - lo[:, None]) / rng[:, None]).ravel()
    codes = bzt32_encode(u).astype("<u4")
    payload = bytearray()
    payload += lo.astype("<f8").tobytes()
    payload += hi.astype("<f8").tobytes()
    payload += codes[:n].tobytes()
    head = bytearray(MAGIC_Y)
    head += struct.pack("!BQQI", VERSION, n, block, b.shape[0])
    head += struct.pack("!I", zlib.crc32(bytes(payload)) & 0xFFFFFFFF)
    return bytes(head) + bytes(payload)


def decode_lossy(blob: bytes):
    blob = bytes(blob)
    if len(blob) < 29 or blob[:4] != MAGIC_Y:
        raise ValueError("not a BZT-FY stream")
    version, n, block, nblocks = struct.unpack_from("!BQQI", blob, 4)
    if version != VERSION:
        raise ValueError("unsupported version")
    if n > MAX_ITEMS or block == 0 or nblocks != (n + block - 1) // block:
        raise ValueError("invalid metadata")
    need = 29 + 16 * nblocks + 4 * n
    if len(blob) != need:
        raise ValueError(f"payload length mismatch: {len(blob)} != {need}")
    (crc,) = struct.unpack_from("!I", blob, 25)
    if zlib.crc32(blob[29:]) & 0xFFFFFFFF != crc:
        raise ValueError("checksum mismatch")
    pos = 29
    lo = np.frombuffer(blob[pos:pos + 8 * nblocks], dtype="<f8").astype(np.float64)
    pos += 8 * nblocks
    hi = np.frombuffer(blob[pos:pos + 8 * nblocks], dtype="<f8").astype(np.float64)
    pos += 8 * nblocks
    codes = np.frombuffer(blob[pos:pos + 4 * n], dtype="<u4")
    u = bzt32_decode(codes.astype(np.uint32))
    idx = np.minimum(np.arange(n) // block, nblocks - 1)
    rng = np.where(hi - lo > 0, hi - lo, 1.0)
    x = u * rng[idx] + lo[idx]
    bound = float(np.max(rng * 2.0 ** -25))
    return x, bound


# ------------------------------------------------------------------ API

def compress(values, mode: str = "lossy", block: int = 1024) -> bytes:
    return encode_lossless(values) if mode == "lossless" else encode_lossy(values, block)


def decompress(blob: bytes, mode: str = "lossy"):
    if mode == "lossless":
        return decode_lossless(blob)
    return decode_lossy(blob)[0]

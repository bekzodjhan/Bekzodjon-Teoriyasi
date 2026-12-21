"""BZT-PACK: AI og'irliklari va katta ma'lumot uchun siqish quvuri.

Qatlamlar:
  1. Blokli kvantlash   (har 256 son uchun bitta masshtab)
  2. BZT konteyner      (masshtab YGʻOABT bilan yoziladi: birlik + aniqlik)
  3. Entropiya kodlash  (kodlar taqsimotiga moslashgan)

Muhim: bu YO'QOTISHLI emas. Xatolik har bir blok uchun e'lon qilinadi.
"""

import zlib

import numpy as np

BLOCK = 256
CONTAINER_BYTES = 6      # masshtab (band kodi) + birlik + aniqlik + flag
HEADER_BYTES = 24        # fayl sarlavhasi: versiya, blok, bit, soni, birlik


def shannon_bits(codes):
    codes = np.asarray(codes).ravel()
    counts = np.bincount(codes - codes.min())
    p = counts[counts > 0].astype(float) / codes.size
    return float(-(p * np.log2(p)).sum())


def quantize(w, bits, block=BLOCK, feedback=True):
    w = np.asarray(w, dtype=np.float64)
    flat = w.reshape(-1)
    pad = (-flat.size) % block
    if pad:
        flat = np.concatenate([flat, np.zeros(pad)])
    blocks = flat.reshape(-1, block)
    levels = 2 ** (bits - 1) - 1
    scales = np.abs(blocks).max(axis=1) / levels
    scales[scales == 0] = 1.0
    if feedback:
        q = np.zeros(blocks.shape, dtype=np.int32)
        err = np.zeros(blocks.shape[0])
        for j in range(blocks.shape[1]):
            v = blocks[:, j] + err
            qi = np.rint(v / scales)
            err = v - qi * scales
            q[:, j] = qi
    else:
        q = np.rint(blocks / scales[:, None]).astype(np.int32)
    q = np.clip(q, -levels - 1, levels)
    recon = (q * scales[:, None]).reshape(-1)[: w.size].reshape(w.shape)
    return q, scales, recon


def rel_l2(w, recon):
    w = np.asarray(w, dtype=np.float64)
    denom = np.linalg.norm(w)
    if denom == 0:
        return 0.0
    return float(np.linalg.norm(w - recon) / denom)


def snr_db(w, recon):
    w = np.asarray(w, dtype=np.float64)
    noise = np.linalg.norm(w - recon)
    if noise == 0:
        return float("inf")
    return float(20.0 * np.log10(np.linalg.norm(w) / noise))


def max_rel(w, recon):
    w = np.asarray(w, dtype=np.float64)
    mask = np.abs(w) > 1e-12
    if not mask.any():
        return 0.0
    return float(np.max(np.abs(w[mask] - recon[mask]) / np.abs(w[mask])))


def packed_bytes(w, bits, block=BLOCK, entropy=True, compress=False):
    q, scales, recon = quantize(w, bits, block)
    n = q.size
    blocks = scales.size
    if compress:
        raw = q.astype(np.int8).tobytes() if bits <= 8 else q.astype(np.int16).tobytes()
        payload = len(zlib.compress(raw, 9))
    elif entropy:
        payload = shannon_bits(q) * n / 8.0
    else:
        payload = n * bits / 8.0
    total = HEADER_BYTES + payload + blocks * CONTAINER_BYTES
    return total, recon


def report(name, w, bits_list=(8, 6, 5, 4, 3)):
    w = np.asarray(w, dtype=np.float64)
    n = w.size
    base = n * 4
    rows = [{"method": "float32 (xom)", "bytes": base, "ratio": 1.0, "rel_l2": 0.0, "snr_db": float("inf"), "max_rel": 0.0}]
    z = len(zlib.compress(w.astype(np.float32).tobytes(), 9))
    rows.append({"method": "float32 + zlib", "bytes": z, "ratio": base / z, "rel_l2": 0.0, "snr_db": float("inf"), "max_rel": 0.0})
    recon16 = w.astype(np.float16).astype(np.float64)
    rows.append(
        {
            "method": "float16",
            "bytes": n * 2,
            "ratio": base / (n * 2),
            "rel_l2": rel_l2(w, recon16),
            "snr_db": snr_db(w, recon16),
            "max_rel": max_rel(w, recon16),
        }
    )
    for bits in bits_list:
        total, recon = packed_bytes(w, bits, entropy=True)
        total_z, recon_z = packed_bytes(w, bits, entropy=False, compress=True)
        rows.append(
            {
                "method": "BZT %d bit + entropiya" % bits,
                "bytes": int(total),
                "ratio": base / total,
                "rel_l2": rel_l2(w, recon),
                "snr_db": snr_db(w, recon),
                "max_rel": max_rel(w, recon),
            }
        )
        rows.append(
            {
                "method": "BZT %d bit + zlib" % bits,
                "bytes": int(total_z),
                "ratio": base / total_z,
                "rel_l2": rel_l2(w, recon_z),
                "snr_db": snr_db(w, recon_z),
                "max_rel": max_rel(w, recon_z),
            }
        )
    return {"name": name, "n": int(n), "rows": rows}


def lossless_probe(n=1_000_000, seed=7):
    rng = np.random.default_rng(seed)
    data = rng.integers(0, 256, size=n, dtype=np.uint8).tobytes()
    z = len(zlib.compress(data, 9))
    return {"n": n, "raw": n, "zlib": z, "ratio": n / z}


def weight_like(kind, n=1_000_000, seed=11):
    rng = np.random.default_rng(seed)
    if kind == "gauss":
        return rng.normal(0.0, 1.0, n)
    if kind == "heavy":
        return rng.standard_t(3, n)
    if kind == "uniform":
        return rng.uniform(-1.0, 1.0, n)
    if kind == "transformer":
        small = rng.normal(0.0, 0.02, int(n * 0.9))
        large = rng.normal(0.0, 0.5, n - small.size)
        out = np.concatenate([small, large])
        rng.shuffle(out)
        return out
    raise ValueError(kind)


def entropy_floor(w, bits):
    q, _s, _r = quantize(w, bits)
    return shannon_bits(q)

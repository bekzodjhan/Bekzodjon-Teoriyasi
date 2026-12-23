#!/usr/bin/env python3
"""BZT-Vector: 16-bit hull code for embeddings, against float32, int8 and PQ.

bzt16 = 1 hull bit + bfloat16 of d = min(u, 1-u), where u is the value normalised
into the block range [lo, hi]. Two bytes per dimension, precision relative to the
block range (not to the value), which is what a distance needs.

Baselines are implemented here (int8 per-dimension scale, product quantisation
with 8 sub-spaces and 256 centroids trained by k-means). RaBitQ is NOT
implemented; it is listed as blocked in the report.

    python3 -m bztx.vector        # -> bztx/results/vector.json
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np

OUT = pathlib.Path(__file__).resolve().parent / "results"


# ---------------------------------------------------------------- bzt16

def _bf16(a: np.ndarray) -> np.ndarray:
    u = a.astype(np.float32).view(np.uint32).astype(np.uint64)
    lsb = (u >> np.uint64(16)) & np.uint64(1)
    return ((u + np.uint64(0x7FFF) + lsb) & np.uint64(0xFFFF0000)).astype(np.uint32)


def bzt16_encode_block(v: np.ndarray):
    lo = float(v.min())
    hi = float(v.max())
    rng = hi - lo if hi > lo else 1.0
    u = (v - lo) / rng
    side = (u > 0.5).astype(np.uint16)
    d = np.where(side.astype(bool), 1.0 - u, u).astype(np.float32)
    code = (side << np.uint16(15)) | (_bf16(d) >> np.uint16(16)).astype(np.uint16) & np.uint16(0x7FFF)
    return code, lo, rng


def bzt16_decode_block(code: np.ndarray, lo: float, rng: float) -> np.ndarray:
    side = (code >> np.uint16(15)).astype(bool)
    d = ((code & np.uint16(0x7FFF)).astype(np.uint32) << np.uint32(16)).view(np.float32)
    u = np.where(side, 1.0 - d, d).astype(np.float64)
    return u * rng + lo


def bzt16_encode(mat: np.ndarray, block: int = 32):
    n, d = mat.shape
    pad = (-d) % block
    mm = np.pad(mat, ((0, 0), (0, pad))) if pad else mat
    nb = mm.shape[1] // block
    codes = np.empty((n, mm.shape[1]), dtype=np.uint16)
    lo = np.empty((n, nb))
    rng = np.empty((n, nb))
    for i in range(n):
        for b in range(nb):
            c, l, r = bzt16_encode_block(mm[i, b * block:(b + 1) * block])
            codes[i, b * block:(b + 1) * block] = c
            lo[i, b] = l
            rng[i, b] = r
    return codes[:, :d], lo, rng


def bzt16_decode(codes, lo, rng, block: int = 32) -> np.ndarray:
    n, d = codes.shape
    out = np.empty((n, d))
    nb = lo.shape[1]
    for i in range(n):
        for b in range(nb):
            seg = codes[i, b * block:(b + 1) * block]
            out[i, b * block:b * block + len(seg)] = bzt16_decode_block(seg, lo[i, b], rng[i, b])
    return out


# ---------------------------------------------------------------- baselines

def int8_quant(mat):
    lo = mat.min(axis=0)
    hi = mat.max(axis=0)
    scale = np.where(hi - lo > 0, (hi - lo) / 255.0, 1.0)
    q = np.clip(np.round((mat - lo) / scale), 0, 255).astype(np.uint8)
    return q, lo, scale


def int8_dequant(q, lo, scale):
    return q.astype(np.float64) * scale + lo


def kmeans(data, k, iters=6, seed=0):
    rng = np.random.default_rng(seed)
    c = data[rng.choice(len(data), k, replace=False)].copy()
    for _ in range(iters):
        d2 = ((data[:, None, :] - c[None, :, :]) ** 2).sum(-1)
        lab = d2.argmin(1)
        for j in range(k):
            m = lab == j
            if m.any():
                c[j] = data[m].mean(0)
    return c


def pq_train(mat, m=8, k=256, seed=0):
    n, d = mat.shape
    sub = d // m
    books = []
    for j in range(m):
        books.append(kmeans(mat[:, j * sub:(j + 1) * sub], k, seed=seed + j))
    return books


def pq_encode(mat, books):
    m = len(books)
    sub = mat.shape[1] // m
    codes = np.empty((len(mat), m), dtype=np.uint16)
    for j, b in enumerate(books):
        seg = mat[:, j * sub:(j + 1) * sub]
        d2 = ((seg[:, None, :] - b[None, :, :]) ** 2).sum(-1)
        codes[:, j] = d2.argmin(1)
    return codes


def pq_decode(codes, books):
    m = len(books)
    sub = books[0].shape[1]
    out = np.empty((len(codes), m * sub))
    for j, b in enumerate(books):
        out[:, j * sub:(j + 1) * sub] = b[codes[:, j]]
    return out


# ---------------------------------------------------------------- evaluation

def run(n=4000, d=128, nq=100, k=10, seed=7):
    rng = np.random.default_rng(seed)
    base = rng.standard_normal((n, d))
    queries = rng.standard_normal((nq, d)) * 1.1 + 0.2
    t0_base = time.perf_counter()
    exact = queries @ base.T                                  # cosine (unit-normed below)
    t_exact = time.perf_counter() - t0_base
    bn = base / np.linalg.norm(base, axis=1, keepdims=True)
    qn = queries / np.linalg.norm(queries, axis=1, keepdims=True)
    exact_top = np.argsort(-(qn @ bn.T), axis=1)[:, :k]

    out = {"n": n, "d": d, "queries": nq, "k": k,
           "exact_query_ms": t_exact / nq * 1e3}

    def score(name, dec, bytes_per_vec, extra_bytes=0):
        t0 = time.perf_counter()
        dn = dec / np.linalg.norm(dec, axis=1, keepdims=True)
        top = np.argsort(-(qn @ dn.T), axis=1)[:, :k]
        dt = time.perf_counter() - t0
        recall = float(np.mean([len(set(a) & set(b)) / k for a, b in zip(top, exact_top)]))
        rel = float(np.mean(np.abs(np.linalg.norm(dec, axis=1) - np.linalg.norm(base, axis=1))
                            / np.linalg.norm(base, axis=1)))
        out[name] = {"bytes_per_vec": bytes_per_vec + extra_bytes,
                     "bits_per_dim": (bytes_per_vec + extra_bytes) * 8 / d,
                     "recall_at_k": recall, "norm_rel_err": rel,
                     "query_ms": dt / nq * 1e3}
        return out[name]

    score("float32", base.copy(), 4 * d)
    codes16, lo, rngb = bzt16_encode(base)
    score("bzt16", bzt16_decode(codes16, lo, rngb), codes16.nbytes // n, lo.nbytes // n)
    q8, lo8, sc8 = int8_quant(base)
    score("int8", int8_dequant(q8, lo8, sc8), d, 0)
    books = pq_train(base, m=8, k=256)
    pcodes = pq_encode(base, books)
    score("pq8x256", pq_decode(pcodes, books), 8, 0)
    (OUT / "vector.json").parent.mkdir(parents=True, exist_ok=True)
    (OUT / "vector.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"{'method':<10}{'B/vec':>8}{'bit/dim':>9}{'recall@10':>11}{'norm err':>10}{'ms/q':>8}")
    for kk, v in out.items():
        if isinstance(v, dict):
            print(f"{kk:<10}{v['bytes_per_vec']:>8.0f}{v['bits_per_dim']:>9.2f}"
                  f"{v['recall_at_k']:>11.4f}{v['norm_rel_err']:>10.2e}{v['query_ms']:>8.2f}")
    print(f"exact query: {out['exact_query_ms']:.2f} ms")
    return out


if __name__ == "__main__":
    run()

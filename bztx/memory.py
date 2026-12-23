#!/usr/bin/env python3
"""BZT-Memory: KV-cache storage study on a synthetic attention block.

Honest scope: K, Q, V are synthetic. There is no model, no perplexity, no MMLU.
What is measured is exactly what the storage format controls: bytes per token,
the relative error of the attention output, agreement on the top-1 attended
token, and — the quantity BZT-R32 is designed for — the error on 1 - p_max, the
residual of the largest softmax weight.

    python3 -m bztx.memory        # -> bztx/results/memory.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from bztx.bzt_float import decode_lossy, encode_lossy
from bztx.vector import bzt16_decode, bzt16_encode, int8_dequant, int8_quant

OUT = pathlib.Path(__file__).resolve().parent / "results"


def softmax(z):
    z = z - z.max(-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(-1, keepdims=True)


def run(tokens=2048, dim=64, queries=32, seed=11, sharp=1.0, label="diffuse"):
    rng = np.random.default_rng(seed)
    k = rng.standard_normal((tokens, dim)) * 0.9
    k[: tokens // 4] *= 0.1                              # some flat regions
    v = rng.standard_normal((tokens, dim))
    q = rng.standard_normal((queries, dim)) * 1.2 * sharp

    scores = q @ k.T / np.sqrt(dim)
    p_exact = softmax(scores)
    out_exact = p_exact @ v
    res_exact = 1.0 - p_exact.max(1)                      # residual of the top weight
    top_exact = p_exact.argmax(1)

    variants = {}
    variants["float64"] = (k.copy(), tokens * dim * 8)
    variants["float32"] = (k.astype(np.float32).astype(np.float64), tokens * dim * 4)
    codes16, lo, rngb = bzt16_encode(k)
    variants["bzt16_block32"] = (bzt16_decode(codes16, lo, rngb),
                                 codes16.nbytes + lo.nbytes + rngb.nbytes)
    q8, lo8, sc8 = int8_quant(k)
    variants["int8_per_dim"] = (int8_dequant(q8, lo8, sc8), q8.nbytes + lo8.nbytes + sc8.nbytes)
    blob = encode_lossy(k.ravel())
    variants["bzt32_block1024"] = (decode_lossy(blob)[0].reshape(k.shape), len(blob))

    rows = {}
    for name, (kd, nbytes) in variants.items():
        p = softmax(q @ kd.T / np.sqrt(dim))
        out = p @ v
        res = 1.0 - p.max(1)
        top = p.argmax(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            res_rel = np.where(res_exact > 1e-12,
                               np.abs(res - res_exact) / np.maximum(res_exact, 1e-300), 0.0)
        rows[name] = {
            "bytes_per_token": nbytes / tokens,
            "bits_per_value": nbytes * 8 / (tokens * dim),
            "output_rel_err": float(np.linalg.norm(out - out_exact) / np.linalg.norm(out_exact)),
            "top1_agreement": float(np.mean(top == top_exact)),
            "residual_abs_err": float(np.max(np.abs(res - res_exact))),
            "residual_rel_err": float(np.nanmax(res_rel)),
        }

    res = {"label": label, "sharp": sharp, "tokens": tokens, "dim": dim, "queries": queries,
           "residual_range": [float(res_exact.min()), float(res_exact.max())],
           "variants": rows}
    OUT.mkdir(parents=True, exist_ok=True)
    if label == "diffuse":
        (OUT / "memory.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    else:
        (OUT / "memory_peaked.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"{'variant':<16}{'B/token':>9}{'bit/val':>9}{'out err':>10}"
          f"{'top-1':>8}{'res abs':>10}{'res rel':>10}")
    for name, r in rows.items():
        print(f"{name:<16}{r['bytes_per_token']:>9.0f}{r['bits_per_value']:>9.2f}"
              f"{r['output_rel_err']:>10.2e}{r['top1_agreement']:>8.3f}"
              f"{r['residual_abs_err']:>10.2e}{r['residual_rel_err']:>10.2e}")
    print(f"1 - p_max range: {res['residual_range'][0]:.2e} .. {res['residual_range'][1]:.2e}")
    return res


if __name__ == "__main__":
    run(label="diffuse")
    print()
    run(sharp=5.0, label="peaked")

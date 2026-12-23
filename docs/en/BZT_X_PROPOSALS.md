# BZT-X — Technical proposals for Tesla, SpaceX, xAI, Neuralink

> Status: **drafts written by the author**. No contact with any company has been made, no company
> has evaluated or accepted anything, and nothing here is confidential. Numbers marked
> "synthetic" were measured on data generated in this repository, not on company data.

Template per company: problem → BZT answer → architecture → measurable gain → benchmark → risks
→ demo → short proposal text.

---

## 1. SpaceX — telemetry downlink

**Problem.** A satellite downlink is rate-limited and every extra byte costs power. Housekeeping
channels are smooth but occasionally sit close to a limit (battery, thermal margin, propellant
residual), where a small absolute error is a large *relative* error.

**BZT answer.** Two codecs, chosen per channel by `bztx/adaptive.py`:
* smooth channels → **BZT-FL** (lossless, Gorilla XOR) — nothing is lost, ratio 1.40× on synthetic
  telemetry (vs 1.16× for zstd);
* near-limit channels (margins, residuals) → **BZT-R32** — the relative error on `1−x` stays below
  `2^-24` however close `x` gets to the limit (measured threshold: 1 % error only at `d = 3.6e-15`).

**Architecture.**
```
channel → features (entropy, autocorr, sparsity) → codec choice (logged)
        → block header (lo, hi, crc32) → downlink
ground  → crc check → decode → residual check against limit
```

**Measurable gain, real data.** NASA/GSFC OMNI2 hourly values for 2024 (60 days, 1 440 samples),
compared with ZFP at the same target error:

| channel | target | ZFP | BZT-2L |
|---|---|---|---|
| Bz GSM | 1 % | 6.08 | **7.74** |
| Bz GSM | 0.01 % | 3.65 | **4.56** |
| flow speed | 1 % | 6.00 | **8.15** |
| proton density | 1 % | 5.98 | **7.55** |
| flow pressure | 1 % | **9.11** | 7.76 |

On the same real values, the relative error of the residual `1−x` is 6.9× smaller than float32
for Bz and 16.6× smaller for flow speed (5.4e-8 versus 3.8e-7 and 9.3e-7). Where the channel sits
below the mid-point of its range, BZT-R32 is bit-identical to float32 — the format never loses,
it only gains near the boundary.

Open limits: flow pressure is a channel ZFP wins; only 60 days of one year were measured. The
table above uses the ratio mode (LZMA); the fast mode (zstd-3) trades about 25 % of the ratio for
20× the encode speed (19.53× at 366 MB/s versus 25.96× at 18 MB/s on synthetic telemetry).

**Benchmark to run next (not done).** Real housekeeping data (SatNOGS public API, NASA SPICE
kernels for orbital position), with the limit-crossing events annotated. Until that exists, no
claim is made about flight performance.

**Risks.** (1) A fixed 4-byte codec loses to ZFP on sparse channels (6.27× vs 1.99× measured here).
(2) Radiation-induced bit flips: mitigated by CRC32 (rejects, does not correct) — an ECC layer
would be needed. (3) No flight-qualified implementation exists.

**Demo.** `python3 -m bztx.compression` reproduces the table in whitepaper §6.

---

## 2. xAI — KV cache and confidence channels

**Problem.** Long-context inference is bounded by KV-cache memory. Quantising K/V to 8 bits saves
memory but corrupts exactly the quantity that decides an answer: the top softmax weight when it is
already close to 1.

**BZT answer.** **bzt16** (1 hull bit + bfloat16 of `d`, 2 bytes/value) as a middle point between
float32 and int8, and **BZT-R32** (4 bytes) when the residual must survive to `1e-7`.

**Measured (synthetic attention, 2 048 tokens × 64 dim, 32 queries).**

| Variant | bits/value | output rel err | `1−p_max` rel err |
|---|---|---|---|
| float32 | 32 | 2.9e-08 | 1.0e-09 |
| bzt32 | 32.1 | 5.2e-08 | 1.5e-09 |
| bzt16 | 20 | 2.2e-03 | 7.8e-05 |
| int8 | 8.1 | 8.1e-03 | 2.9e-04 |

**Honest position.** No model was run. The deep-residual regime is not reachable with synthetic
attention because the softmax saturates in float64 first. Perplexity, MMLU and token throughput
are **not measured** and are not claimed. The next experiment is: compute the softmax *in* the
reduced format on a small open model and measure perplexity delta at equal bytes.

**Risks.** (1) 20 bits/value is worse than 8-bit int8 in bytes per point of error for diffuse
attention. (2) Any KV scheme must be benchmarked on real long-context tasks before it is useful.

---

## 3. Tesla — sensor and vector memory

**Problem.** On-vehicle storage and bandwidth for embeddings, LiDAR-adjacent pipelines and 3D
vector memory; a distance is needed, not the coordinate.

**BZT answer.** **bzt16** per 32-dimension block: the block range plus a hull code relative to that
range, so the quantisation error is proportional to the block's own scale.

**Measured (synthetic, 4 000 × 128-dim, 100 queries, cosine).**

| Method | bits/dim | recall@10 |
|---|---|---|
| float32 | 32 | 1.000 |
| bzt16 | 18 | 0.999 |
| int8 per-dim | 8 | 0.988 |

**Honest position.** bzt16 is a middle point; int8 is smaller for a slightly lower recall. The
claim that survives is: *18 bits/dim with recall 0.999 on synthetic Gaussian vectors*. No GPS,
LiDAR or robotics data was used; no coordinate error bound was measured on real maps.

**Next.** Public GPS traces and LiDAR scans (KITTI-style) with a per-axis error budget; distance
error separated from coordinate error, as the master prompt requires.

---

## 4. Neuralink — neural time series

**Problem.** Multi-channel neural signals at high sample rates; compression must be lossless or
have a medically defensible bound, and must never silently corrupt a sample.

**BZT answer.** **BZT-FL** lossless (bit-exact, CRC32 verified — 0 of 3 000 corruptions accepted
after the fix) with a **budgeted lossy** mode where the bound `(hi−lo)·2^-25` is computed and
returned with the data.

**Measured.** Lossless 1.40× on smooth synthetic signals; the bound is verified in tests
(`test_lossy_bound_holds_on_negative_and_large`). No neural data was used.

**Risks.** (1) Real spike trains are sparse and bursty — the measured sparse-case ratio (1.99×
lossy, 3.18× lossless) is the relevant number, not the smooth one. (2) Any clinical use needs
regulatory validation that a codec paper cannot provide.

---

## 5. One-paragraph proposal (reusable)

> We have a 32-bit number format whose relative error on the distance to a limit does not degrade
> as the value approaches that limit, with a published proof, a monotone key variant, and a
> measured comparison against binary32/64, posit32 and takum32 on identical inputs
> (`docs/en/BZT_X_WHITEPAPER.pdf`). On synthetic data it matches float64's accuracy on residuals at
> half the width, is 3× better than float32 storage in a wide-accumulator pipeline, and is neutral
> to slightly worse than ZFP or int8 on tasks where the boundary does not matter. We are looking
> for a partner with real data and a real acceptance test; the codec, the tests and the negative
> results are open.

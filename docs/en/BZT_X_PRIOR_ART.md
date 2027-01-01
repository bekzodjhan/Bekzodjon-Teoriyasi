# BZT-X — Prior art and novelty position

> This is a **technical** prior-art survey written by the author. It is not a legal opinion, it
> does not establish freedom to operate, and it does not predict patentability. A patent attorney
> must review anything before filing.

Sources were found through the arXiv API on 2026-12-23 and are cited by identifier. Google
Scholar, IEEE Xplore, ACM DL, Springer, Nature, OpenReview and patent databases were **not**
systematically searched (no access from this machine); that is the main gap in this survey.

## 1. Number formats

| Work | ID / date | Relationship to BZT |
|---|---|---|
| Posit arithmetic, standard 2022 | posit standard; hardware: SPADE 2601.17279 (2026-01), EULER-ADAS 2605.06875 (2026-05), FlexPosit 2609.04724 (2026-09) | tapered precision around 1; **measured here**: 1 % residual threshold 7.7e-8 |
| Takum (logarithmic and linear) | Hunhold, 2408.10594 (2024-08, v4); SIMD 2503.14067 (2025-03); FFT/Arnoldi 2504.21197, 2504.21130 (2025-04) | the closest competitor; **measured here**: 7.7e-8, same as posit on residuals |
| Tekum (balanced ternary) | 2512.10964 (2025-11) | ternary variant of the same tapered idea |
| GoldenFloat | 2606.05017 (2026-06) | φ-derived static split, RTL generator, FPGA codec |
| Variable Point | 2512.00186 (2025-11) | fixed-point-like, larger dynamic range |
| WINT | 2607.09775 (2026-07) | configurable mantissa/exponent split |
| bfloat16 / FP8 (E4M3, E5M2) | OCP / IEEE layouts | measured here as baselines |
| MX / microscaling (MXFP4/6/8, NVFP4) | 2611.32873 (2026-11), 2612.32523 (2026-12), MxGemmini 2612.33574 (2026-12) | block scale + low-bit element; BZT's block mode is the same idea with a hull element |
| LNS error analysis | 2401.17184 (2024-01) | the model for the kind of theorem BZT needed (T1 here) |
| Unum / interval arithmetic | Gustafson, 2015– | the "ubit" idea is close to the hull idea in spirit; BZT drops the interval and keeps the distance |

**Novelty that appears defensible:** encoding `d = min(x, 1−x)` explicitly, with a proven relative
bound on the residual and a monotone-key variant, and the head-to-head measurement against
takum32/posit32. Nothing was found in this search that encodes the hull distance as the primary
quantity at 32 bits.

## 2. Compression

| Work | ID / date | Relationship |
|---|---|---|
| ZFP | library, used as a baseline here | block transform, error-bounded; beat BZT-FY on 4 of 7 synthetic sets |
| SZ3 | cited in 2609.24294, 2611.32651 | prediction + quantisation + entropy coding |
| EBCC v0.2 | 2510.22265 (2025-10) | two-layer (base + sparse residual) — the architecture BZT-FY lacks |
| Alert-preserving lossy compression | 2611.32894 (2026-11) | correctness defined as "same alert states" — the right acceptance test for telemetry |
| Gorilla XOR | Pelkonen et al., VLDB 2015 | BZT-FL's lossless scheme is this; cited, not claimed |
| Blosc / zstd / LZ4 / LZMA | libraries | measured baselines |

**Position:** BZT-FL is Gorilla-style; BZT-FY is block-range + hull. Neither is a new compression
algorithm. The contribution is the element format and its bound, not the container.

## 3. Coding theory

| Work | ID / date | Relationship |
|---|---|---|
| rANS worst-case redundancy | 2612.05965 (2026-12) | gives the tool to bound BZT's mixed-radix packing; not yet applied |
| Band-ESS (streaming enumerative coding) | 2208.07111 | enumerative coding with a streaming interface |
| Set Shaping Theory | 2606.16746 (2026-06) | claims coding below the KT bound by expanding the sequence; **contested** — BZT must not be built on it |
| LLM weight compression near Shannon | 2606.15789 (2026-06) | current practice for weight entropy coding |

## 4. Low-precision numerics

| Work | ID / date | Relationship |
|---|---|---|
| Stochastic rounding exact in expectation | 2612.34793 (2026-12-21) | measured here as a counter-test; reaches the same order as BZT storage |
| "A wider state, not wider arithmetic" | 2611.05365 (2026-11) | explains why the drift claim fails; measured here |
| Just enough accuracy for iterative refinement | 2612.31671 (2026-12) | precision selection per operation |
| FastTwoSum conditions | 2601.17198 (2026-01) | error-free transformations |
| Rigorous LNS analysis | 2401.17184 (2024-01) | template for T1 |

## 5. Vector and memory

| Work | ID / date | Relationship |
|---|---|---|
| RaBitQ | not implemented here (**blocked**) | binary quantisation + rotation; would be the fair ANN baseline |
| Codec-Gauge (KV cache) | 2607.20538 (2026-07) | learned gauge before compression |
| KIVI / KVQuant / PagedAttention | cited in the master prompt; not run here | no model available in this environment |

## 6. Summary table

| BZT piece | New? | Closest prior art | Evidence in this repo |
|---|---|---|---|
| hull encoding of `1−x` | **yes, in this form** | posit/takum taper | T6 table, M11 |
| residual bound | new proof, standard technique | LNS analysis 2401.17184 | T1 |
| monotone key | new variant | IEEE-754 sortable keys | M13 |
| ring ladder | not new | LNS / subnormal ladder | M4, M5 |
| mixed-radix packing | **not new** | enumerative coding / rANS | §3 prior art |
| block range | not new | MX | §6 compression |
| two-layer residual | not new, **not implemented** | EBCC, ZFP | — |
| "no information loss" | **not supported** for `\|n\|` large | — | M4, M5, M12 |

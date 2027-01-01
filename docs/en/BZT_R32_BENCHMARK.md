# BZT-R32 vs binary32, binary64 and posit — measured benchmark

**Author:** Xudoyberdiyev Bekzodjon Xamroqul o'g'li (Bekzodjon Theory) · Tashkent
**Date:** 2026-12-23 · **Version:** 1.0 · **Code and data:** `bench/` in this repository · **Licence:** MIT

> **What this document is.** A reproducible measurement of one narrow question: *when a number
> lives near 1 — a confidence, a probability, a cosine, a remaining margin — how much of that
> number survives storage in a 32-bit word?* Four formats are compared on identical inputs:
> binary64, binary32, BZT-R32 and a reference posit (es = 2, 16 and 32 bit). Every figure below
> comes from `bench/run.py` and can be regenerated in about 30 seconds. Nothing here is a
> marketing claim: where BZT-R32 loses, the loss is printed in the same table.

---

## 1. Summary

| Question | Measured answer |
|---|---|
| Does BZT-R32 beat binary32 on the residual `1 − p` of a probability near 1? | **Yes, and by a wide margin.** At `1 − p = 1.1e-7` the relative error is `5.9e-2` (binary32) vs `3.7e-9` (BZT-R32): 1.6 × 1e7 times smaller. From `1 − p ≈ 2e-9` binary32 loses the residual **entirely** (relative error 1.0). |
| Does it beat binary64? | **No — it ties it**, while using half the bytes. Both are limited by the binary64 input itself, not by the codec. |
| Does it beat posit32? | **Only for deep residuals.** posit32 dies at `1 − p ≈ 4e-11` (relative error 1.0) and carries `6.9e-3` error at `1.1e-7`; BZT-R32 carries `3.7e-9` there. For ordinary probabilities (0.1 … 0.9) **posit32 is better** (`1.2e-9` vs `4.0e-8`). |
| Does BZT-R32 improve ordinary arithmetic? | **No.** Below 0.5 it is bit-identical to binary32 (proved by test). Long accumulation drift is therefore identical: `3.3e-4` at 1e5 steps, `5.2e-2` at 1e7 steps for both. |
| Accumulated cross-entropy, 1e6 samples with `p → 1` | binary32 `1.3e-2` relative error; **BZT-R32 `1.3e-11`**; that is 10^9 times smaller with the same word size. |
| Distance to a boundary (remaining margin) | At `margin = 1e-6`: binary32 `1.3e-2`, posit32 `1.6e-3`, **BZT-R32 `2.6e-9`** (5 × 1e6 better than binary32). |
| Telemetry (orbit channels, block-normalised) | **posit32 is the most accurate 32-bit format here** (`7.1e-6` km vs binary32 `1.1e-4` km vs BZT-R32 `5.7e-5` km). BZT-R32 is ~2× better than binary32, not more. |
| Speed, memory (Python reference) | binary64 4.6e8, binary32 9.2e8, BZT-R32 1.2e8 round-trips/s; posit reference 1.2e5/s. Memory: 0.24 GiB for 1e6 agents × 64 states, half of binary64. |

**One sentence:** BZT-R32 is a *domain-specific* 32-bit format. It preserves information that
binary32 and posit32 destroy when a value approaches a boundary, it costs nothing in bytes, and it
gives **no advantage** outside that region.

## 2. The format under test

BZT-R32 is the 32-bit member of the "core + hull" family (`v2-yadro-halqa/`). As implemented in
`bench/formats.py` it is:

| Field | Bits | Meaning |
|---|---|---|
| hull side | 1 | `0` → `x = d`; `1` → `x = 1 − d` |
| payload | 31 | binary32 exponent + mantissa of `d = min(x, 1 − x)` |

So the codec stores the *distance to the nearer boundary* at its own magnitude. For `x ≤ 0.5` the
code is bit-identical to binary32 (side = 0), so BZT-R32 is exactly as accurate as binary32 there —
no more. The different behaviour starts above 0.5.
Decoding needs nothing but the 32 bits — this was verified by a test, because an earlier draft of
the idea passed the scale in from outside the code, which would have invalidated every number.

Three reference formats complete the comparison: IEEE binary32 and binary64, and posit16/posit32
with `es = 2` following the Posit Standard 2022 layout, implemented with exact integer arithmetic
and round-to-nearest-even.

## 3. Method, and the rules that keep it fair

1. **Deterministic inputs.** No random number generators anywhere; inputs are analytic functions of
   the sample index (`test_no_randomness_in_benchmark_source`).
2. **Same input to every format.** One array, five codecs, each measured on its own round trip.
3. **Self-contained codecs.** `decode` receives only the stored code.
4. **Relative error is guarded.** `|approx − exact| / max(|exact|, tiny)`; the reference for the
   residual `1 − p` is **analytic** (`e^{-g}/(1+e^{-g})`) so the cancellation inside `1 − p` is not
   counted as codec error.
5. **Equal treatment of domain limits.** BZT-R32 requires `[0, 1]`. For telemetry every format is
   fed the same block-normalised stream (block = 512 samples, `min`/`max` stored as binary64, 16
   bytes per block charged to all formats equally).
6. **Speed numbers are for these Python implementations**, not for native CPU or GPU code.

## 4. Task A — AI probabilities, confidence, residuals

### 4.1 The residual of a probability as `p → 1`

Input: `p = 1 − d` with `d` from `2.7e-1` down to `1.3e-14`; metric: relative error of the
recovered residual `1 − p`.

| `1 − p` (exact) | binary64 | binary32 | **BZT-R32** | posit32 | posit16 |
|---|---|---|---|---|---|
| 2.7e-01 | 0 | 7.0e-08 | 4.0e-08 | **1.2e-09** | 3.8e-04 |
| 1.2e-01 | 2.3e-16 | 8.5e-08 | 2.3e-08 | **8.5e-09** | 5.2e-04 |
| 1.8e-02 | 3.9e-16 | 1.6e-06 | 5.6e-09 | 9.8e-08 | 4.5e-03 |
| 3.4e-04 | 1.4e-14 | 4.3e-05 | 2.2e-08 | 1.5e-06 | 2.7e-01 |
| 6.1e-06 | 1.2e-12 | 8.0e-04 | 1.2e-08 | 1.9e-04 | 1.0 |
| 1.1e-07 | 2.0e-10 | 5.9e-02 | **3.7e-09** | 6.9e-03 | 1.0 |
| 2.1e-09 | 1.8e-08 | 1.0 | **7.2e-08** | 8.1e-01 | 1.0 |
| 3.8e-11 | 3.2e-07 | 1.0 | **3.2e-07** | 1.0 | 1.0 |
| 6.9e-13 | 1.0e-05 | 1.0 | **1.0e-05** | 1.0 | 1.0 |
| 1.3e-14 | 6.0e-04 | 1.0 | **6.0e-04** | 1.0 | 1.0 |

Read the table by column: binary32 and posit16 lose the residual completely at the bottom;
posit32 survives four rows deeper; BZT-R32 tracks binary64 all the way down **in four bytes**.
Read it by row: for the largest residuals (top two rows) posit32 is the most accurate format in the
table and BZT-R32 is no better than binary32 — the hull is not engaged.

![A1 — relative error of the stored residual 1−p as the probability approaches 1. BZT-R32 overlaps binary64 at the deep end and plateaus at ~4e-8; binary32 dies at 1e-9.](../../bench/results/figures/fig_a_residual.png)

### 4.2 Softmax output vectors (ordinary probabilities)

2 000 rows × 8 classes, deterministic logits.

| Format | max abs err | max rel err | row-sum drift |
|---|---|---|---|
| binary64 | 0 | 0 | 2.2e-16 |
| binary32 | 1.49e-08 | 5.91e-08 | 3.63e-08 |
| BZT-R32 | 1.49e-08 | 5.91e-08 | 3.63e-08 |
| posit32 | **9.31e-10** | **7.43e-09** | **2.56e-09** |
| posit16 | 6.10e-05 | 4.74e-04 | 1.53e-04 |

BZT-R32 and binary32 are **identical to the last bit** on this task, because softmax scores sit in
the interior of the domain. If the goal were only ordinary probability vectors, posit32 would be the
better 32-bit choice.

### 4.3 Accumulated cross-entropy with `p → 1`

1e6 samples, `p = 1e-6` below 1 with a deterministic wobble; the loss is summed sample by sample.

| Format | steps | relative error of the accumulated loss |
|---|---|---|
| binary64 | 1 000 000 | 0 |
| binary32 | 1 000 000 | **1.33e-02** |
| **BZT-R32** | 1 000 000 | **1.33e-11** |
| posit32 | 100 000 | 4.06e-05 |

A training loop that accumulates a loss of this shape in binary32 loses **1.3 %** of the value over
a million samples; BZT-R32 loses `1.3e-11`. The reason is the per-sample error: binary32 stores
`p` at magnitude 1 (absolute error `6e-8`, i.e. `6e-2` relative to the residual `1e-6`), BZT-R32
stores the residual itself (relative error `6e-8`).

![A3 — relative error of the accumulated cross-entropy](../../bench/results/figures/fig_a_cross_entropy.png)

*Caveat, stated plainly:* production training normally mitigates this with a compensated
(sum in binary64) accumulator. This measurement isolates the *storage* format with an uncompensated
binary32 accumulator; it is not a claim that every float32 trainer is 1.3 % wrong.

## 5. Task B — telemetry: storage size and reconstruction error

Analytic Kepler orbit (`a = 7000 km`, `e = 0.0005`) sampled at 1 s, 100 000 samples, nine channels
— position, velocity, altitude, bus temperature, battery voltage. Each channel is block-normalised
to `[0,1]`, stored in the format, reconstructed and compared with the binary64 truth.

| Channel (raw) | binary64 | binary32 | BZT-R32 | posit32 | posit16 |
|---|---|---|---|---|---|
| `pos_x` max abs err (km) | 4.5e-13 | 1.13e-04 | 5.67e-05 | **7.08e-06** | 4.6e-01 |
| `vel_x` max abs err (km/s) | 8.9e-16 | 1.22e-07 | 6.12e-08 | **7.65e-09** | 5.0e-04 |
| `battery_V` max abs err (V) | 0 | 2.86e-09 | 1.43e-09 | **1.79e-10** | 1.17e-05 |
| bytes per value (incl. header) | 8.03 | 4.03 | 4.03 | 4.03 | 2.03 |

Delta-coded variant (`d[t] = v[t] − v[t−1]`, same normalisation, reconstruction by cumulative sum):

| Channel (delta) | binary32 | BZT-R32 | posit32 |
|---|---|---|---|
| `pos_x` max abs err (km) | 1.59e-05 | 8.54e-06 | **9.02e-07** |
| `battery_V` max abs err (V) | 1.30e-10 | 4.96e-11 | **1.38e-11** |

**Result for telemetry: BZT-R32 is ~2× better than binary32 and consistently beaten by posit32.**
Block normalisation pushes the samples towards the top of the range, which is exactly where posit's
tapered precision is strongest. This is the clearest case in the report where BZT-R32 is *not* the
right tool, and it is reported as such.

![B — rate/distortion for the orbit channel pos_x, raw and delta coded](../../bench/results/figures/fig_b_rate_distortion.png)

## 6. Task C — guidance residuals and long accumulation

### 6.1 `1 − cos θ` on unit vectors

50 000 direction vectors on a deterministic sweep; each component stored in the format, the stored
vector re-normalised and `1 − cos θ` compared with the exact value.

| Format | max abs err | max relative err | median relative err |
|---|---|---|---|
| binary64 | 0 | 0 | 0 |
| binary32 | 2.98e-08 | **1.00** | 9.85e-09 |
| BZT-R32 | 1.49e-08 | **5.90e-08** | 4.39e-09 |
| posit32 | **1.86e-09** | 3.80e-01 | **6.11e-10** |
| posit16 | 1.22e-04 | 1.00 | 4.09e-05 |

The median is similar for the 32-bit formats; the **worst case is not**: binary32 and posit32
occasionally lose `1 − cos θ` completely (relative error = 1), BZT-R32 stays below `6e-8`. For a
guidance loop that watches a residual, the tail is what matters.

### 6.2 Accumulation drift

`x += v·dt`, `v += a·dt`, the state stored in the format after **every** step. State scaled so it
stays below 0.5, i.e. inside the region where BZT-R32 is bit-identical to binary32.

| steps | binary64 | binary32 | BZT-R32 |
|---|---|---|---|
| 1e3 | 4.2e-15 | 4.60e-06 | 4.60e-06 |
| 1e4 | 4.8e-14 | 2.71e-05 | 2.71e-05 |
| 1e5 | 1.1e-12 | 3.30e-04 | 3.30e-04 |
| 1e6 | 1.1e-11 | 3.49e-03 | identical by construction |
| 1e7 | 5.9e-12 | 5.20e-02 | identical by construction |

This is the negative result that any honest comparison has to publish: **BZT-R32 does not reduce
accumulation drift.** It cannot — below 0.5 it *is* binary32.

### 6.3 The distance to a boundary (this is where the format lives)

Accumulate a normalised budget until `x` stops one margin short of 1, then look at the stored
margin `1 − x` — the quantity a guidance or safety loop actually consumes.

| margin `1 − x` | binary64 | binary32 | **BZT-R32** | posit32 | posit16 |
|---|---|---|---|---|---|
| 1e-3 | 0 | 1.29e-05 | **4.75e-08** | 1.70e-06 | 2.34e-02 |
| 1e-6 | 0 | 1.33e-02 | **2.55e-09** | 1.62e-03 | 1.0 |
| 1e-9 | 0 | 1.0 | **0** | 1.0 | 1.0 |

At a one-in-a-billion margin, only BZT-R32 (4 bytes) and binary64 (8 bytes) still know the margin;
binary32 and posit32 report zero.

![C2 — relative error of the stored margin as the boundary is approached](../../bench/results/figures/fig_c_margin.png)

### 6.4 Sum of many small corrections

1e5 corrections of `≈1e-9` summed: binary64 0, binary32 `7.27e-11`, BZT-R32 `7.27e-11` (identical),
posit32 `6.99e-10`, posit16 `4.97e-04`. Again: no advantage for BZT-R32 outside the boundary region.

## 7. Speed and memory (Python reference implementations)

| Format | round trips / s | measured as |
|---|---|---|
| binary64 | 4.59e8 | store + read back |
| binary32 | 9.22e8 | store + read back |
| BZT-R32 | 1.19e8 | encode + decode (NumPy bit operations) |
| posit16 | 2.03e5 | encode + decode (scalar reference) |
| posit32 | 1.18e5 | encode + decode (scalar reference) |

BZT-R32 costs about 8× a binary32 copy (4× a binary64 copy) in NumPy and is ~1000× faster
than the scalar posit reference used here. These are Python-level numbers. A native implementation of the related BZT-30
integer codec already exists in `hpc/bzt_hpc.cpp` (byte-exact against the Python reference,
OpenMP build), but it was **not** used for these figures and no GPU timing has been run.

![Throughput and memory footprint](../../bench/results/figures/fig_speed_memory.png)

Memory, 1e6 agents × 64 state values = 64 × 1e6 values: binary64 0.48 GiB · binary32 0.24 GiB ·
BZT-R32 0.24 GiB · posit32 0.24 GiB · posit16 0.12 GiB.

## 8. Where BZT-R32 wins, ties and loses

| Situation | Verdict | Evidence |
|---|---|---|
| Probability/confidence with `1 − p < 1e-6` | **win** vs binary32, posit32; tie with binary64 at half the bytes | §4.1 |
| Accumulated loss / confidence metric with `p → 1` | **win** (1.3e-11 vs 1.3e-2) | §4.3 |
| Remaining margin / distance to a limit | **win** (2.6e-9 vs 1.3e-2) | §6.3 |
| Worst-case `1 − cos θ` in a guidance residual | **win on the tail** (5.9e-8 vs 1.0), loses on the median to posit32 | §6.1 |
| Ordinary softmax probabilities (0.1 … 0.9) | **tie** with binary32, **lose** to posit32 | §4.2 |
| Raw telemetry, block-normalised | **lose** to posit32, ~2× better than binary32 | §5 |
| Long accumulation, sums of small numbers | **tie** with binary32 (identical), lose to binary64 | §6.2, §6.4 |
| Bytes per value | 4 (same as binary32/posit32), half of binary64 | §7 |

**What would have to be true for BZT-R32 to be the wrong choice:** the application never needs more
than 24 bits of *relative* precision on a quantity that approaches a known boundary, or it needs
wide dynamic range, where posit/binary32 win.

## 9. AI City — the architecture this measurement supports

The proposal (Bekzodjon Theory, "AI City"): agents live inside a simulated city, each with a
persistent state, and they reach the physical world through a narrow API. Two claims are made for
the numeric layer; only the first is measured here.

**Measured — the substrate.** A city of 1e6 agents with 64 state values each costs 0.24 GiB in a
32-bit BZT-R32 layout versus 0.48 GiB in binary64, and the part of the state that encodes
*confidence* (`1 − p`) survives at binary64 fidelity down to `1 − p ≈ 1e-11` (§4.1). A dense city of
that size therefore fits in the memory of a single mid-range GPU, and its agents do not silently
become "certain" (binary32 collapses every confidence below `2e-9` to exactly 1.0).

**Proposed, not measured — the city itself.** Agent scheduling, message framing (the existing
`codecs/bzt_qhcp.py` frame: CRC32 + SHA-256 + sequence number), the API membrane to real systems,
and the claim that such a city is cheaper to run than one large model. **No city-scale simulation
was run for this report.** The honest statement is: the storage layer is measured; the architecture
is an engineering plan with a measurable next step (below).

**Next measurable step for AI City** (a test, not an assertion): a 1e4-agent city, 10^8 state
updates per simulated hour, with the confidence channel logged; success criteria fixed in advance —
(1) no agent state exceeds its memory budget, (2) the mean absolute error of stored confidence
stays below `1e-9` relative, (3) the framing layer detects 100 % of injected corruptions. That is a
week of engineering on one GPU, and it would turn the proposal into a measurement.

## 10. Space applications — what the numbers already say

| Space quantity | Format consequence | Measured |
|---|---|---|
| Star-tracker / attitude cosine residuals | near-1 quantity; binary32 loses the tail | §6.1 |
| Remaining propellant / remaining delta-v margin | boundary quantity | §6.3 |
| Guidance residual `1 − cos θ` accumulated over a burn | boundary + accumulation | §6.1, §6.4 |
| Raw telemetry downlink (position, voltage, temperature) | wide dynamic range; posit32 better | §5 |

None of this is a claim about flight hardware. Radiation-induced bit flips, real sensor noise and
calibration drift are not modelled here; the integer BZT-30 codec is the one with a CRC-protected
container, and that is a different layer (`codecs/bzt30.py`).

## 11. Supercomputer and quantum — planned, not done

This section exists to be explicit about what has **not** been measured.

**HPC / GPU.** The next run should be a native kernel (CUDA or SYCL) of the BZT-R32 encode/decode
pairs, measured against `__nv_bfloat16`/binary32/binary64 on the same tensors: (a) throughput,
(b) achieved memory bandwidth, (c) end-to-end time of a softmax + loss-accumulation kernel where
the loss is stored in each format. Prediction to be tested: because BZT-R32 is one comparison and
one bit-or on the exponent field, it should land within ~2× of a binary32 store; this is a
prediction, not a result.

**Quantum.** BZT-R32 is a classical storage format; a quantum computer cannot "store a float"
directly. The honest question is the *circuit cost* of the arithmetic: how many Toffoli/CNOT gates
are needed for a reversible BZT-R32 add and for the hull comparison, compared with a reversible
binary32 adder. That is a well-posed, measurable experiment on a simulator (Qiskit/QuEST) at 30–50
qubits, and it has not been run. No claim in this report depends on it.

## 12. Threats to validity

1. **Implementation, not standard.** BZT-R32 is implemented here for the first time as a
   self-contained codec; a different hull policy (for example a ring index) would give different
   numbers.
2. **Posit is a scalar reference** written for this report. Its accuracy numbers are standard
   posit behaviour (verified against known encodings and monotonicity), but its speed numbers are
   not representative of a hardware posit unit.
3. **Synthetic inputs.** The orbit is analytic and noise-free; real telemetry has sensor noise,
   which would dominate the codec error at these levels.
4. **No compensated accumulators.** §4.3 isolates the storage format; production code often adds
   compensation.
5. **Hardware.** All timings are CPython + NumPy on one machine, recorded in `results.json`.

## 13. Reproduction

```bash
pip install numpy matplotlib reportlab pytest pillow
python3 -m bench.run            # ~30 s -> bench/results/results.json + results.csv
python3 -m bench.charts         # -> bench/results/figures/*.png
python3 -m pytest bench/test_formats.py -q      # 15 tests
python3 tools/md2pdf.py docs/en/BZT_R32_BENCHMARK.md docs/en/BZT_R32_BENCHMARK.pdf "BZT-R32 benchmark"
```

The machine, Python and NumPy versions are stored in `results.json` under `meta`.

## 14. Qisqa xulosa (o'zbekcha)

1. **BZT-R32 u qadar ham "hamma joyda yaxshiroq" format emas.** U bitta aniq holatda ustun:
   son **1 ga yaqinlashganda** — ishonch (`1−p`), kosinus qoldig'i, chegara oralig'i (margin).
2. **O'lchandi:** `1−p = 1.1e-7` da float32 xatosi `5.9e-2`, BZT-R32 xatosi `3.7e-9`
   (1.6×1e7 marta aniqroq), 4 baytda. `1−p ≈ 2e-9` dan pastda float32 qoldiqni **butunlay
   yo'qotadi**.
3. **float64 bilan teng, lekin yarim xotira bilan** — ikkisi ham kirish ma'lumotining o'z chegarasida.
4. **1e6 namunali cross-entropy yig'indisi:** float32 `1.3e-2` xato, BZT-R32 `1.3e-11`.
5. **Chegara aniqligi:** `margin = 1e-6` da float32 `1.3e-2`, BZT-R32 `2.6e-9`.
6. **Qayerda yutqazadi (yashirmaymiz):** oddiy softmax ehtimolliklarida float32 bilan bir xil,
   posit32 undan aniqroq; telemetriyada posit32 eng aniq; uzoq akkumulyatsiyada float32 bilan
   **bayt-baytga bir xil** (0.5 dan pastda u shunchaki float32).
7. **AI City:** o'lchangan qism — 1e6 agent × 64 holat = 0.24 GiB (float64 da 0.48 GiB) va ishonch
   kanali 1e-11 gacha saqlanadi. Shahar arxitekturasining o'zi — taklif, sinov hali qilinmagan.
8. **Superkompyuter/kvant:** o'lchanmagan. Reja §11 da yozilgan; hech qanday da'vo unga bog'liq emas.

## Appendix A — the whole codec, in twelve lines

```python
import numpy as np

def bzt32_encode(x):                      # x: float64 array in [0, 1] -> uint32
    side = x > 0.5
    d = np.where(side, 1.0 - x, x).astype(np.float32)      # distance to the nearer edge
    return (side.astype(np.uint32) << 31) | (d.view(np.uint32) & 0x7FFFFFFF)

def bzt32_decode(code):                   # uint32 -> float64, nothing else needed
    d = (code & 0x7FFFFFFF).view(np.float32).astype(np.float64)
    return np.where((code >> 31).astype(bool), 1.0 - d, d)
```

`1.0 - x` and `1.0 - d` are exact in binary64 (Sterbenz), so the only rounding is the one into
binary32 on `d` — which is the point: the rounding happens at the scale of the residual, not at the
scale of the value.

## Appendix B — environment of this run

| Field | Value |
|---|---|
| generated (UTC) | 2026-12-23T19:21:22Z |
| Python / NumPy | 3.13.15 / 2.5.5 |
| platform | Linux-6.8.0-1055-gke-x86_64 (glibc 2.41) |
| full run wall time | 31.7 s |
| quick (CI) run | `python3 -m bench.run --quick` |
| tests | 15 passed (`bench/test_formats.py`) |

## Appendix C — how to attack this report

The fastest way to break it is to attack one of these three places, and each is testable:

1. **The hull is the only mechanism.** Replace the hull with a plain binary32 store and every
   advantage in §4.1, §4.3 and §6.3 must disappear; if it does not, the harness is leaking
   information.
2. **The comparison must be per-bit.** If a 4-byte format is compared with binary64 on accuracy
   alone, BZT-R32 looks mediocre. It is only interesting at equal word size.
3. **The inputs are synthetic.** Real sensor noise at `1e-6` relative would swamp the codec error
   in §5 and would remove the telemetry conclusion entirely.


---

**Files.** `bench/formats.py` (codecs) · `bench/tasks.py` (measurements) · `bench/run.py` (runner) ·
`bench/charts.py` · `bench/test_formats.py` (15 tests) · `bench/results/results.json` (all numbers) ·
`bench/results/results.csv` · `bench/results/figures/` · this document.

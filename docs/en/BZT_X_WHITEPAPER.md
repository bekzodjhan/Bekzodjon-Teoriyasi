# BZT-X — Universal Adaptive Numerical Computing

**Whitepaper and verification report, v1.1 — 2026-12-23**
Xudoyberdiyev Bekzodjon Xamroqul o'g'li · MIT licence · repository `bekzodjhan/Bekzodjon-Teoriyasi`

> Scope note. This document reports what was **measured on this machine** and marks everything
> else as partial, blocked or unverified. No result below is claimed for hardware that was not
> used (no GPU kernel, no CUDA, no quantum device, no real LLM training run). Every number can be
> reproduced with `python3 -m bztx.run_all`; the raw output is in `bztx/results/*.json`.

---

## 1. What BZT is, in one page

The theory has one idea that survives contact with measurement, and several that do not survive
as stated. The idea that survives:

> For a quantity that is consumed **relative to a boundary** (a probability near 1, a margin
> above a threshold, a residual from a limit), the useful information is the distance to the
> boundary, not the value. Store that distance.

BZT-R32 is the concrete form: 1 hull bit (which side of ½) + 31 bits that hold
`d = min(x, 1−x)` as binary32. Decoding needs nothing but the 32 bits.

```python
def bzt32_encode(x):                     # x in [0,1] -> uint32
    side = x > 0.5
    d = np.where(side, 1.0 - x, x).astype(np.float32)
    return (side.astype(np.uint32) << 31) | (d.view(np.uint32) & 0x7FFFFFFF)

def bzt32_decode(code):                  # uint32 -> float64
    d = (code & 0x7FFFFFFF).view(np.float32).astype(np.float64)
    return np.where((code >> 31).astype(bool), 1.0 - d, d)
```

The claim that follows is narrow, provable, and measured in §3–§4:

> At 4 bytes per value, BZT-R32 is the only format whose **relative error on the residual
> `1 − x` does not degrade as `x → 1`**.

Everything else in the theory — rings, packing many digits into one cell, "no information loss",
the city — is either a different, older idea (mixed-radix / enumerative coding, tapered formats)
or is not yet measured. §12 places each piece against the literature.

---

## 2. Audit: what exists, and what is wrong with it

`python3 -m bztx.audit` walks the repository and hashes the codecs the theory rests on.

| Kind | Files | Lines |
|---|---|---|
| Python | 78 | 12 208 |
| Markdown | 82 | 10 359 |
| C++ | 3 | 868 |
| Shell | 6 | 368 |
| C | 1 | 50 |
| **Total** | **170** | **23 853** |

Test inventory: 9 test files, 92 test functions (79 pre-existing + 12 new in `bztx/tests`).

### 2.1 Findings registry

| ID | Finding | Severity | Evidence | Fix |
|---|---|---|---|---|
| M6 | `bzt3/ring.encode` raises `ValueError` / `OverflowError` on NaN and ±Inf | **High** | `ring.encode(nan)` → `ValueError: cannot convert float NaN to integer` | typed `CodecError` or a NaR code |
| M4 | The ring bound `0.5·10^-(p+k+1)` cannot be reached for `\|n\| ≥ 100`, because `decode` materialises a binary64 | **High** | at `k=8` the claimed bound is 5e-16, `ulp(101) = 1.4e-14` | `decode_pair() -> (n, d)`, or use BZT-R32 |
| M13 | `bzt32_encode` is **not monotone** as an unsigned key (`0.6 → 0xBECCCCCD`, `0.9 → 0xBDCCCCCD`) | **High** | 10-point sweep | `bzt32_encode_ordered` (complement on the far side); accuracy unchanged |
| — | No integrity check: a single flipped byte was accepted in 1280 of 1528 cases | **High** | `bztx/security.py` before the fix | CRC32 in the header — after the fix, 0 of 3000 accepted |
| M5 | The claim "1e-15 below an integer" needs an input contract: `101 - 1e-15 == 101.0` | Medium | binary64 evaluation | `from_pair(n, d)` or decimal strings |
| M7 | "A BZT-R code is 49 bits" assumes `\|n\| < 2^24` | Medium | nucleus bit length | state the condition |
| M12 | With a binary64 interface, the residual collapses before encoding for 6 of 15 `(n, k)` combinations | Medium | `n=1e9, k=8` → input collapses | BZT-R32 stores `d` itself |

Full detail: `docs/en/BZT_X_MATH.md`, `bztx/results/mathcheck.json`.

---

## 3. Mathematics

### Theorem 1 (rounding bound)

Let `x ∈ [0,1]`, `d = min(x, 1−x)`, and `x̂ = decode(encode(x))` with round-to-nearest-even into
binary32. Then

```
|x̂ − x| ≤ d · 2^-25        and        |(1 − x̂) − (1 − x)| ≤ d · 2^-25
```

*Proof.* If `x ≤ ½` then `d = x` is already a binary64 number in `[0,½]`; if `x > ½` then
`d = 1 − x` is exact in binary64 (Sterbenz: `½ ≤ x ≤ 1 ≤ 2x`). Rounding `d` to binary32 with RNE
gives `|r − d| ≤ ulp₃₂(d)/2 ≤ d·2^-24/2`. Decoding computes `r` or `1 − r`, and `1 − r` is again
exact (Sterbenz, since `r ≤ ½`). Hence the error equals `|r − d|`. ∎

Measured over 202 000 points: worst `|x̂−x|/d = 2^-24.6`, i.e. inside the bound (check M11).

*Caveat:* for `d < 2^-126` the binary32 value is subnormal and the bound becomes absolute
(`2^-150`), not relative.

### Theorem 2 (bit-identity with binary32 below ½)

For every `x ∈ [0, ½]` the BZT-R32 code is the plain binary32 bit pattern of `x`, so BZT-R32 and
binary32 make **identical** errors there. Consequence: any claim that BZT improves accumulation
of small values in `[0,½]` is false by construction — measured in §5.

### Theorem 3 (the residual bound is not achievable by a value format)

For a 4-byte format that stores `x` itself with `F` fraction bits, the relative residual error is
`≳ 2^-F·x/d`, which diverges as `d → 0`. BZT-R32's bound is constant. This is the whole
theoretical content of the format.

### Theorem 4 (monotone keys — a correction)

As originally implemented the code is **not** monotone in `x`; the far side stores `bits32(d)`,
which decreases as `x` grows. Sorting compressed keys therefore scrambles `[½,1]`. Storing the
**complement** of `bits32(d)` gives a strictly monotone uint32 key with identical accuracy
(`bzt32_encode_ordered`, max error 1.3e-8 on the sweep). This matters for any database, index or
vector store that sorts keys.

---

## 4. The threshold table (T6) — the core evidence

Question: at which residual `d = 1−x` does a format stop resolving `1−x`? Measured with a 220-point
log sweep, median over 7 neighbouring points (`bztx/results/thresholds.json`).

| Format | bytes | 1 % | 10 % | 100 % |
|---|---|---|---|---|
| float64 | 8 | 3.6e-15 | 4.2e-16 | 4.9e-17 |
| **BZT-R32** | **4** | **3.6e-15** | **4.2e-16** | **4.9e-17** |
| posit32 | 4 | 7.7e-08 | 1.7e-08 | 1.7e-09 |
| **takum32** (Hunhold) | 4 | 7.7e-08 | 1.7e-08 | 2.0e-09 |
| linear takum32 | 4 | 7.7e-08 | 1.7e-08 | 1.7e-09 |
| float32 | 4 | 2.1e-06 | 1.6e-07 | 2.9e-08 |
| float16 | 2 | 1.8e-02 | 1.4e-03 | 2.2e-04 |
| bfloat16 | 2 | 1.5e-01 | 1.1e-02 | 1.8e-03 |
| fp8 e4m3 | 1 | 4.9e-01 | 1.6e-01 | 3.0e-02 |

![Residual precision versus distance to the boundary](figures/bztx_thresholds.png)

*Figure 1 — measured relative error of the stored residual against `d = 1−x` (median of 220
points). BZT-R32 tracks float64 to `d = 1e-16`; float32, posit32 and takum32 saturate at 100 %
around `1e-8 .. 1e-9`.*

Three readings:

1. **BZT-R32 matches float64** on this task at half the width. That is the headline.
2. **takum32 does not beat BZT here** (7.7e-08 vs 3.6e-15) — the format that the literature
   proposes as posit's successor behaves like posit on the boundary problem. This is the first
   head-to-head measurement against takum in this repository, and it is the honest answer to
   "is someone already ahead of us?" on this axis.
3. BZT-R32's 100 % column is not a codec limit: it is where the **binary64 input** itself can no
   longer hold the residual (`1 − d == 1.0`). With a wider input the format would go further.

---

## 5. Counter-tests: does the advantage survive?

The earlier report (§4.3 of `BZT_R32_BENCHMARK.pdf`) showed `1.3e-11` against float32's `1.3e-2`
for a million-sample loss sum. That comparison holds the accumulator at float64 and varies only
the storage. Real code does not work that way. `bztx/countertests.py` runs the same sum with the
standard remedies, at 10^5 steps:

| Variant | relative error |
|---|---|
| float32, plain | 6.5e-04 |
| float32 + Kahan | 7.9e-05 |
| float32 + stochastic rounding | 7.3e-08 |
| float32 storage, wide accumulator | 1.5e-10 |
| BZT-R32 storage, **narrow** accumulator | 6.5e-04 |
| **BZT-R32 storage, wide accumulator** | **5.4e-11** |
| float64 | 4.6e-14 |

Honest conclusion:

* The `10^9×` figure is a **storage-only** number. In a realistic pipeline it is ~3×
  (5.4e-11 vs 1.5e-10) — real, reproducible, and much smaller than advertised.
* Stochastic rounding (arXiv:2612.34793) and a wide accumulator (arXiv:2611.05365) reach the same
  order of magnitude **without changing the format**. Any claim that the format alone fixes
  accumulation is wrong.
* The correct claim is: *at equal width, BZT-R32 storage plus a wide accumulator is the best of
  the 4-byte options measured here; the gain over float32 storage is ~3×.*

Position drift (the v2 claim "drift 0 with BZT") does not reproduce: with a float32 accumulator
BZT is bit-identical to float32 (§3, Theorem 2), and with a wide accumulator it is not better
than float32 storage. **The drift claim is withdrawn.**

---

## 6. Compression: the two-layer codec BZT-2L

### 6.1 The first attempt, and why it was not good enough

A fixed-rate codec (4 bytes/value + block range = "BZT-FY") loses to ZFP wherever the data has
structure that a variable-rate coder can exploit:

| Dataset | BZT-FY (4 B) | ZFP at same error | BZT-FL lossless | lzma | zstd |
|---|---|---|---|---|---|
| telemetry | 1.99 | **2.08** | 1.40 | 1.65 | 1.16 |
| orbit | **1.99** | 1.70 | 1.00 | 1.58 | 1.18 |
| random | 1.99 | **2.08** | 0.94 | 1.06 | 1.04 |
| weights | 1.99 | **2.13** | 0.95 | 5.44 | 3.72 |
| sparse | 1.99 | **6.27** | 3.18 | 9.04 | 8.46 |
| gps | **1.99** | 1.44 | 1.00 | 1.59 | 1.24 |
| counter | 1.99 | **2.46** | 3.62 | 30.5 | 6.52 |

A fixed 4-byte element cannot beat 6× on sparse data. The lesson is the one EBCC v0.2
(arXiv:2510.22265) already teaches: the element format is not the container. So BZT got a
two-layer container.

### 6.2 Design

**Layer 1 (base).** Per block of 1024 values: `lo` and `hi` as binary64, then one **tapered hull
code** per value — `1 side bit + 5 exponent bits + m mantissa bits` of `d = min(u, 1−u)`, where
`u` is the value normalised into the block range. Because the exponent of `d` is stored
explicitly, the *relative* error of the residual is `2^-(m+1)` however small `d` gets. A b-bit
uniform quantiser cannot do this: its error is fixed relative to the block range.

**Layer 2 (sparse correction).** Values whose absolute error exceeds the target are re-stored as
full 32-bit hull codes (`varint index + 4 bytes`).

**Container.** Bit-plane shuffle (all bit 0 of every value, then bit 1, ...) followed by LZMA or
Zstandard, plus CRC32.

### 6.3 Synthetic data, rate-distortion at matched error

`python3 -m bztx.rate_distortion`, 50 000 values per set. `zfp@err` is ZFP re-run at the error
BZT-2L actually achieves, so the comparison does not give BZT a looser error budget.

| Dataset | target | ZFP | ZFP at BZT's error | **BZT-2L** | BZT bits |
|---|---|---|---|---|---|
| telemetry | 1e-2 | 4.00 | 4.66 | **18.93** | 10 |
| telemetry | 1e-4 | 2.98 | 4.00 | **8.44** | 17 |
| telemetry | 1e-6 | 2.33 | 3.12 | **6.77** | 19 |
| orbit | 1e-2 | 2.49 | 4.68 | **46.61** | 9 |
| orbit | 1e-4 | 1.96 | 3.25 | **20.52** | 11 |
| orbit | 1e-6 | 1.66 | 2.40 | **7.53** | 18 |
| gps | 1e-2 | 3.28 | 3.12 | **15.40** | 9 |
| gps | 1e-4 | 2.41 | 2.98 | **15.38** | 9 |
| gps | 1e-6 | 1.97 | 2.25 | **8.88** | 12 |
| counter | 1e-2 | 2.92 | 4.23 | **267.4** | 15 |
| counter | 1e-6 | 2.02 | 3.68 | **183.8** | 18 |
| sparse | 1e-2 | 14.31 | 15.52 | **21.68** | 11 |
| sparse | 1e-6 | **7.10** | 7.70 | 6.02 | 9 |
| weights | 1e-6 | **3.03** | 2.66 | 2.31 | 9 |
| random | 1e-6 | **2.39** | 2.59 | 1.69 | 9 |

Reading: BZT-2L wins by 1.4–18× on smooth, correlated and integer-like data, and loses at the
tightest tolerance on data where the block range is dominated by outliers (sparse, weights,
random). ZFP is a mature C codec with SIMD; BZT-2L is 400 lines of NumPy and is roughly 50×
slower. **Speed is not claimed.**

### 6.4 Real spacecraft data (OMNI2, 2024)

`python3 -m bztx.realdat` — NASA/GSFC SPDF OMNI2 hourly values, 60 days (1 440 samples), columns
per the official format file: Bz GSM (word 17), proton density (24), flow speed (25), flow
pressure (29).

| Channel | target | ZFP | **BZT-2L** | winner |
|---|---|---|---|---|
| Bz GSM (nT) | 1e-2 | 6.08 | **7.74** | BZT |
| Bz GSM | 1e-3 | 4.72 | **6.43** | BZT |
| Bz GSM | 1e-4 | 3.65 | **4.56** | BZT |
| Bz GSM | 1e-5 | **3.12** | 2.80 | ZFP |
| flow speed (km/s) | 1e-2 | 6.00 | **8.15** | BZT |
| flow speed | 1e-4 | 3.62 | **4.63** | BZT |
| proton density | 1e-2 | 5.98 | **7.55** | BZT |
| proton density | 1e-4 | 3.84 | **4.53** | BZT |
| flow pressure (nPa) | 1e-2 | **9.11** | 7.76 | ZFP |
| flow pressure | 1e-4 | **4.91** | 4.33 | ZFP |

Boundary behaviour on the same real values, float32 versus BZT-R32:

| Channel | float32 residual error | **BZT-R32 residual error** | gain |
|---|---|---|---|
| Bz GSM | 3.75e-07 | **5.40e-08** | 6.9× |
| flow speed | 9.34e-07 | **5.63e-08** | 16.6× |
| proton density | 3.38e-07 | **5.42e-08** | 6.2× |
| flow pressure | 5.45e-08 | 5.45e-08 | 1.0× (all values in the lower half — Theorem 2) |

The last row is the theorem making a prediction on real data and being right: when values sit
below the half-way point, BZT-R32 stores the same bits as float32, so there is no gain and no
loss.

### 6.5 Native kernel (`bztx/native/bzt2l.c`)

400 lines of C, no dependencies, same stream format as the Python reference. The unit tests
require **byte-identical output** between the two implementations, and that contract caught two
real defects (§6.7).

Kernel speed, 1 000 000 values, `bits=14`, median of 5 runs, 4 vCPU AMD EPYC 9B14:

| Implementation | encode MB/s | decode MB/s |
|---|---|---|
| NumPy (reference) | 32 | 22 |
| C, 1 thread | 164 | 280 |
| **C, 4 threads (OpenMP)** | **224** | **347** |
| ZFP (C, SIMD) | 294 | 242 |

Decode is now ahead of ZFP; encode is 24 % behind. Packing is threaded over planes, which is safe
because plane `p` owns bits `[p·n, (p+1)·n)` and `n` is a multiple of 8; unpacking is threaded over
value chunks instead. The first version threaded unpacking over planes as well, and since every
plane ORs into the same `code[i]`, it raced — the decoded error jumped to 600× and the benchmark
showed it on the first run.

### 6.6 Wrapper: fast mode and ratio mode

The bit-plane stream is not the last step; a general compressor runs on top of it. Same data, same
target error, 4 threads, median of 3:

| Data | wrapper | ratio | enc MB/s | dec MB/s |
|---|---|---|---|---|
| telemetry | none | 4.76× | 472 | 743 |
| telemetry | **zstd-3** | **19.53×** | 366 | 671 |
| telemetry | lzma-6 | 25.96× | 18 | 395 |
| counter-like | none | 7.01× | 648 | 926 |
| counter-like | **zstd-3** | **1349×** | 624 | 911 |
| counter-like | lzma-6 | 5797× | 97 | 828 |
| random | **zstd-3** | **6.62×** | 341 | 671 |
| random | lzma-6 | 6.80× | 22 | 333 |

Against ZFP at the same target error:

| Data | BZT-2L zstd-3 | ZFP | BZT-2L lzma-6 |
|---|---|---|---|
| telemetry | **19.53×** — 366 / 671 MB/s | 5.33× — 420 / 432 MB/s | 25.96× — 18 / 395 MB/s |
| counter-like | **1349×** — 624 / 911 MB/s | 6.42× — 480 / 541 MB/s | 5797× — 97 / 828 MB/s |
| random | **6.62×** — 341 / 671 MB/s | 4.66× — 372 / 297 MB/s | 6.80× — 22 / 333 MB/s |

The v1.2 statement that BZT-2L encodes 5–20× slower than ZFP was true of the **LZMA mode only**.
With zstd-3 the gap is 13 % on telemetry, −30 % (BZT faster) on counter-like and 8 % on random,
while the ratio stays 1.4–210× better. Two modes are shipped, not one: `fast` (zstd-3) and
`ratio` (lzma-6).

### 6.7 Bit-exactness across implementations, and what broke it

The first C build decoded the same bytes into *different* values than NumPy — in the last bit.
Cause: `gcc -march=native` contracts `u*rng + lo` into a single FMA instruction, which is not the
same as separate multiply and add in binary64. The kernel is therefore built with
`-ffp-contract=off -fno-fast-math`, and `bztx/tests/test_bztx.py` compares **bytes** and **decoded
values** against the reference on every run. Anyone porting this format must do the same; a
"bit-exact" claim is worthless without disabling FP contraction.

### 6.8 What is still missing

* No SIMD intrinsics and no GPU. Threading is OpenMP only, and it scales 1.4× on 4 cores because
  the packing loop is memory-bound.
* Block size and base width are chosen by a linear sweep, not analysed.
* LZMA is a ratio-first wrapper; a zstd-level-3 mode is measured but not tuned.

### 6.9 Block size is the encoder's biggest lever

The block is the unit that shares one `lo`/`hi` pair, so it decides how much range
each value is coded against and how many 16-byte block headers are paid. Until v1.3
the encoder fixed it at 1024 and searched only `bits`. Searching the block as well
(`encode_best`) changes the result by more than any other knob.

Target error 1 % of range, ratio mode (lzma-6), 100 000 values unless stated:

| Data | 512 | 1024 | 2048 | 4096 | 8192 | 16384 | chosen | gain vs 1024 |
|---|---|---|---|---|---|---|---|---|
| telemetry | 28.71 | 38.28 | 36.68 | 44.42 | 52.44 | 55.04 | **16384** | +44 % |
| random | 9.52 | 9.95 | 10.30 | 10.53 | 10.75 | 10.96 | **16384** | +10 % |
| weights | 9.63 | 9.96 | 10.28 | 10.53 | 10.74 | 10.97 | **16384** | +10 % |
| sparse | 25.65 | 28.52 | 30.50 | 32.42 | 33.43 | 33.93 | **16384** | +19 % |
| gps | 14.35 | 16.58 | 19.51 | 22.90 | 28.05 | 35.61 | **16384** | +115 % |
| counter | 716.85 | 784.31 | 751.88 | 833.33 | 869.57 | 847.46 | **8192** | +11 % |
| Bz_GSM | 8.86 | 9.03 | — | — | — | — | **1024** | +0 % |
| N_p | 8.94 | 9.29 | — | — | — | — | **1024** | +0 % |
| P_dyn | 10.11 | 10.32 | — | — | — | — | **1024** | +0 % |

Same at 0.01 % of range:

| Data | 512 | 1024 | 2048 | 4096 | 8192 | 16384 | chosen | gain vs 1024 |
|---|---|---|---|---|---|---|---|---|
| telemetry | 9.03 | 10.66 | 10.55 | 10.01 | 10.84 | 10.94 | **16384** | +3 % |
| random | 4.69 | 4.80 | 4.89 | 4.96 | 5.01 | 5.06 | **16384** | +5 % |
| weights | 4.71 | 4.80 | 4.88 | 4.95 | 5.01 | 5.07 | **16384** | +6 % |
| sparse | 14.18 | 14.98 | 15.79 | 16.34 | 16.68 | 16.93 | **16384** | +13 % |
| gps | 14.35 | 16.58 | 19.51 | 22.90 | 28.05 | 35.61 | **16384** | +115 % |
| counter | 716.85 | 711.74 | 595.24 | 573.07 | 531.91 | 476.19 | **512** | +1 % |
| Bz_GSM | 4.51 | 4.56 | — | — | — | — | **1024** | +0 % |
| N_p | 4.47 | 4.53 | — | — | — | — | **1024** | +0 % |
| P_dyn | 5.62 | 5.70 | — | — | — | — | **1024** | +0 % |

Three readings:

* Long smooth series want **large** blocks: telemetry reaches 55.04× at 16384 against
  38.28× at 1024, gps 35.61× against 16.58× (+115 %), sparse 33.93× against 28.52×.
* A counter-like ramp wants the **largest** block it can survive (8192, 869.57×) or a
  small one at tight tolerance (512, 716.85×) - its per-block range grows with the block
  and the codes stop repeating.
* The short OMNI2 channels (1440 values) only admit 512 or 1024, so the search buys
  almost nothing there. They are too short to profit.

The search costs 2-15 s per 100 000 values: it decodes every candidate (see §6.11), and
the decoder is untouched because `block` was always in the header.

### 6.10 Real spacecraft ephemerides (JPL Horizons + SatNOGS/SGP4)

Five objects, three orbital regimes, two public sources.

| Source | Points | Where it comes from | Sampling | SHA-256 (first 16) |
|---|---|---|---|---|
| ISS | 8641 | SatNOGS TLE + SGP4 | LEO, TLE+SGP4, 10 s | `1705a50aecd792c0` |
| GOES16 | 1441 | SatNOGS TLE + SGP4 | GEO, TLE+SGP4, 60 s | `b1731ef544094fbf` |
| Parker | 2881 | JPL Horizons | heliocentric, 30 min | `5ba201553ab28043` |
| Moon | 1489 | JPL Horizons | geocentric, 30 min | `b9039b906796060a` |
| Voyager1 | 1461 | JPL Horizons | heliocentric, 6 h | `943c237b3f602b07` |

`python3 -m bztx.orbital` re-fetches and prints the same hashes; raw responses live in
`data/horizons/`. Frames as delivered: ICRF heliocentric for Parker and Voyager 1, ICRF
geocentric for the Moon, TEME for the TLE-propagated satellites.

A data-integrity note that changed the dataset: JPL small-body id `25544` is the asteroid
*Renerogers*, not the ISS. Coding it as "ISS" produced a 2×10⁸ km arc, which the
orbit-radius check caught. Horizons does not carry routine Earth satellites, so LEO and
GEO come from real TLEs pulled from SatNOGS and propagated with SGP4. Radii were checked
before use: ISS 6 785-6 803 km at 7.66 km/s, GOES-16 42 150 km at 3.08 km/s, Moon
3.62-4.06×10⁵ km, Parker 2.6×10⁷-1.1×10⁸ km, Voyager 1 2.4×10¹⁰ km.

Six channels per object, 30 in total, each coded on its own. Ratio mode with the block
search, tolerance as a fraction of the channel span, median over the 30 channels.

**Protocol, before the number.** BZT-2L is a transform, so every BZT ratio here is its
output through LZMA-6. ZFP is a complete codec and is reported twice: raw, and with the
same LZMA-6 stage applied. The symmetric column is the fair comparison; the published lead
(wrapped BZT over raw ZFP) is kept because v2.0 shipped it. Both come from
`python3 -m bztx.backend_envelope`; this table is rendered by `python3 -m bztx.render_tables`,
so the prose cannot drift from the measurement again.

<!-- table:envelope begin -->
| Allowed error | BZT-2L | ZFP (raw) | published lead | ZFP + LZMA-6 | symmetric lead | per channel: wins, median (worst) |
|---|---|---|---|---|---|---|
| 1 % | **19.37×** | 7.31× | 2.65× | 12.55× | **1.54×** | 30/30, 1.47× (1.04×) |
| 0.1 % | **10.77×** | 5.78× | 1.86× | 8.31× | **1.30×** | 30/30, 1.26× (1.10×) |
| 0.01 % | **6.50×** | 4.67× | 1.39× | 5.96× | **1.09×** | 27/30, 1.07× (0.89×) |
| 10⁻⁵ | **4.97×** | 3.78× | 1.32× | 4.42× | **1.12×** | 25/30, 1.08× (0.95×) |
| 10⁻⁶ | **4.01×** | 3.16× | 1.27× | 3.51× | **1.14×** | 28/30, 1.08× (0.97×) |
| 10⁻⁷ | **3.20×** | 2.72× | 1.18× | 2.95× | **1.09×** | 25/30, 1.04× (0.94×) |
<!-- table:envelope end -->

That is the operating envelope, and it has **no crossover under either protocol**: BZT-2L is
smaller than ZFP at every tolerance measured, from 1 % down to 10⁻⁷. The 1 % lead is 2.65×
against raw ZFP and **1.54×** once ZFP is given the same entropy stage; the two columns
differ by exactly the backend's contribution, which §6.15 measures separately.

This contradicts what v1.5 published, and the correction is the point of §6.11. That
version reported a crossover between 10⁻⁴ and 10⁻⁵ and explained it structurally - "our
base spends bits uniformly, so it needs 20+ bits and the residual layer costs more than
it saves". The explanation was wrong. The encoder's search stopped at 18 bits and the
format at 25, so the search never reached the point where a wide base replaces the
residual layer entirely. Raise the cap to 40 and bisect instead of scanning, and the
crossover disappears: ISS.X meets 10⁻⁷ at 27 bits and 3.16×, against ZFP's 2.60×.

#### Equal allowed error is not equal achieved error

At a 0.1 % budget on ISS.X (8.7 km), BZT-2L stores 10.3× and lands at 8.5 km of error;
ZFP stores 5.9× and lands at 3.5 km, well inside the budget it was given. So at **equal
allowed error** BZT-2L is 1.4-1.9× smaller, and at **equal achieved error** BZT-2L is
0.69× of ZFP. Both numbers are published; which matters depends on whether the tolerance
is a contractual limit or a target.

#### Against float32

At float32's own error BZT-2L needs **0.69×** of float32's bytes (31 % fewer) and 0.82× of
ZFP's. That is a different claim from v1.5, which reported 0.86× of float32 and
said BZT-2L was not a float32 replacement. With the wide base it is one - on smooth
state vectors, at float32's precision, for 31 % fewer bytes.

#### OMNI2, one channel at a time

| Channel | 1 % | 0.1 % | 0.01 % | 0.001 % |
|---|---|---|---|---|
| Bz_GSM | 9.03 (zfp 6.08) | 6.43 (zfp 4.72) | 4.56 (zfp 3.65) | 2.42 (zfp 3.12) |
| V_sw | 9.44 (zfp 6.00) | 6.52 (zfp 4.36) | 4.62 (zfp 3.62) | 2.70 (zfp 3.10) |
| N_p | 9.29 (zfp 5.98) | 6.36 (zfp 4.67) | 4.53 (zfp 3.84) | 2.68 (zfp 3.10) |
| P_dyn | 10.32 (zfp 9.11) | 8.89 (zfp 6.40) | 5.70 (zfp 4.91) | 4.49 (zfp 4.00) |

Flow pressure (P_dyn) used to be the channel ZFP won at 1 % (9.11× against 7.76×). After
the hull fix in §6.11 BZT-2L codes it at 10.32× residual-free, and it now wins at every
tolerance measured here.

#### What this does not cover

* One sampling rate per object; nothing here covers a varying ground-station cadence.
* No attitude, no quaternions, no time-tagged event records - only state vectors.
* TLE orbits are SGP4 output, so their smoothness is partly the model's; the Horizons
  rows are the agency's own smooth fit. Either way this measures how well the codec
  follows a smooth arc, not the vehicle.

### 6.11 Two bugs the bit accounting found

Section 6.10 left an open question: why does the codec lose below 10⁻⁵? Guessing was not
good enough, so the stream was split into its four sections (header with lo/hi, base
planes, residual indices, residual values) and each was compressed separately
(`bztx/bitacct.py`). The answer was immediate:

| Channel, tolerance | total | base | residual | header |
|---|---|---|---|---|
| ISS.X, 1 % | 14.10× | 73 % | 27 % | 4 % |
| ISS.X, 0.01 % | 6.47× | 98 % | 1 % | 2 % |
| ISS.X, 10⁻⁵ | 2.89× | 50 % | 51 % | 1 % |
| ISS.X, 10⁻⁷ | 1.77× | 8 % | **101 %** | 0 % |

At 10⁻⁷ the base layer carries almost nothing and the residual layer carries everything:
five to seven bytes per sample, which bounds the ratio near 1.2-1.8 no matter what. That
sent the search to the base layer, and two defects fell out of it.

**1. Block extremes were wrong by half the range.** `enc_d` took the exponent from
`frexp`, and `frexp(0)` is `(0.0, 0)`, so `d = 0` - the block minimum and the block
maximum, present in every block - encoded as `k = 1, q = 0` and decoded to 0.5, i.e. the
middle of the block. The residual layer patched those samples, which is why every test
passed: the error bound `2⁻⁽ᵐᵇⁱᵗˢ⁺¹⁾` was simply violated on the two extreme values of
every block and nobody looked there. `d = 0` now codes at the top of the taper and
decodes to `2⁻³²` of the range.

**2. Carry went the wrong way.** When rounding the mantissa overflowed (`f` rounds to
1.0), the code moved to `k + 1` - the *smaller* octave - instead of `k - 1`. `d = 0.4995`
with three mantissa bits decoded to 0.125, a quarter-range error on a value in the middle
of the block. Both sides now step down.

Both are fixed in Python and in the C kernel, and the kernel is still byte-identical to
the reference (5 576 611 bytes on the standard suite). New tests: block extremes exact,
carry direction, and a 240-case property test that the residual-free error never exceeds
`2⁻⁽ᵐᵇⁱᵗˢ⁺¹⁾`.

Measured effect, median over the 30 spacecraft channels:

| Allowed error | before | after | change |
|---|---|---|---|
| 1 % | 13.07× | **19.37×** | +48 % |
| 0.1 % | 10.09× | **10.77×** | +7 % |
| 0.01 % | 6.47× | **6.50×** | +0.5 % |
| 10⁻⁵ | 2.82× | 2.85× | +1 % |
| 10⁻⁶ | 1.68× | 1.71× | +2 % |

and the synthetic ladder moved with it: telemetry 18.91× → 38.28× at block 1024, 31.89×
→ 55.04× at 16384; flow pressure 7.76× → 10.32×, which is how ZFP lost its last 1 %
channel on OMNI2.

Two earlier hypotheses are re-measured on the fixed codec and still fail, so they stay
unimplemented:

* *Per-block bit width (format v2)*: segmenting flow pressure as an upper bound gives
  6.71× with 4 segments (against 10.32× for one stream) and 8
  segments cannot meet the tolerance at all. Header and per-segment renormalisation cost
  more than the adaptivity wins.
* *An 8-bit base*: 5.15× against 7.16× at 9 bits and 10.32×
  residual-free at 9 bits.

**3. The search could not reach the answer, and the format forbade it.** The accounting
above says the residual layer dominates at tight tolerance. The obvious response is
"then widen the base until no residual is needed" - but `encode_best` scanned bits 9-18
and `encode` rejected anything above 25, so the widest base the search could even try
carried a quantum of 2⁻²⁰ of the range. Everything below that fell into the residual
layer by construction. The v1.5 explanation for the crossover - "our base spends bits
uniformly, so the residual layer costs more than it saves" - described a limit of the
search, not of the codec.

The search now bisects the residual-free width up to 40 bits (the error is monotone in
`bits`), checks the neighbours, and tries residuals in a short window below that point.
On a 400-sample Moon arc it returns the same configuration as an exhaustive scan over
every block, width and residual flag. The format accepts 8-40 bits; streams with ≤25 bits
decode exactly as before, so nothing published earlier is invalidated.

The result is the envelope in §6.10 with no crossover, and a residual layer that is
simply not used once a wide base is cheaper: at 10⁻⁷ on ISS.X the encoder picks 27 bits,
no residuals, 3.16× against ZFP's 2.60×.

The accounting left one idea open: run-length coding the exponent stream, on the
assumption that the exponent is nearly constant at tight tolerances. §6.14 measures that
assumption and it is false - the exponent planes are the *largest* part of the base
(2 964 of 3 384 bytes on ISS.X at 1 %), because `d` sweeps the whole taper within a
block. Splitting the stream makes every case worse. The idea is dead, not pending.

### 6.12 Gaps and attitude

Two conditions the envelope did not cover.

**Ground-station gaps.** A station sees a satellite in passes, so the archive has holes.
Real ISS state vectors are decimated in bursts - keep ten samples, drop the rest - and
nothing is interpolated; the holes stay holes. ISS.X, ratio at 1 %, 0.1 %, 0.01 %
(BZT-2L, ZFP in brackets):

| Pattern | Samples | 1 % | 0.1 % | 0.01 % |
|---|---|---|---|---|
| keep10_drop0 | 8641 | 19.86 (7.39) | 10.75 (5.87) | 6.49 (4.39) |
| keep10_drop10 | 4321 | 12.78 (7.13) | 8.07 (5.62) | 5.36 (4.23) |
| keep10_drop30 | 2161 | 11.03 (6.99) | 7.24 (5.53) | 5.01 (4.18) |
| keep5_drop25 | 1441 | 9.30 (6.35) | 6.45 (5.00) | 4.58 (3.84) |
| keep3_drop27 | 865 | 7.72 (5.77) | 5.71 (4.53) | 4.21 (3.53) |

Gaps cost ratio, as they must: 19.86× continuous down to 7.72× at 90 % loss. The lead
over ZFP narrows from 2.69× to 1.34× for the same reason - the smoothness we exploit is
what the gaps destroy. Both codecs degrade; neither collapses.

**Attitude.** The LVLH frame is what flight software points in, and its quaternion is a
normalised four-vector - a shape the position/velocity channels never exercise. It is
derived here from the same real ISS position and velocity (no invented data), and the
norm is checked to 10⁻¹² before coding:

| Channel | 1 % | 0.1 % | 0.01 % |
|---|---|---|---|
| qw | 24.04 (7.22) | 13.07 (5.39) | 7.38 (4.43) |
| qx | 20.00 (7.82) | 11.16 (5.70) | 6.65 (4.70) |
| qy | 18.04 (7.11) | 10.26 (5.68) | 6.37 (4.35) |
| qz | 28.85 (7.81) | 15.38 (5.72) | 8.06 (4.72) |

That is the strongest result in the paper, and the easiest to overstate. This attitude is
LVLH-to-inertial for a stable nadir-pointing satellite, so three of the four channels are
nearly constant and the fourth is a slow sinusoid; a slew-heavy profile would be harder.
What it does show is that a normalised four-vector is nothing special to the codec - it
codes like any other smooth channel, with no special handling and no constraint
violation.

**Not covered:** attitude with slews, star-tracker noise, and time-tagged event records.
Those need a data source we do not have.

### 6.13 Ten years of solar wind, and an exponent field that earns nothing

**Long horizon.** The 60-day OMNI2 sample says nothing about how the ratio behaves across
solar minimum, solar maximum and the data gaps between them. `bztx/omni_long.py` pulls
`omni2_2015..2024.dat` from SPDF (ten files, SHA-256 of each kept in
`data/omni2_2015_2024.json`), extracts the same four channels and keeps one 543 kB npz.
The raw 110 MB of text is cached and git-ignored, so the extraction is reproducible
without shipping it.

87229 hourly samples per channel, 2015-2024, ratio at 1 %, 0.1 %, 0.01 %
(BZT-2L, ZFP in brackets):

| Channel | Samples | 1 % | 0.1 % | 0.01 % | Block |
|---|---|---|---|---|---|
| Bz_GSM | 87342 | 13.73 (7.59) | 8.99 (5.60) | 5.73 (4.15) | 16384 |
| N_p | 86881 | 13.48 (8.26) | 8.04 (5.94) | 5.66 (4.34) | 16384 |
| V_sw | 87022 | 13.85 (6.02) | 8.48 (4.70) | 5.53 (3.85) | 16384 |
| P_dyn | 87672 | 18.07 (8.84) | 10.91 (6.25) | 6.89 (4.84) | 16384 |

The long series compresses *better* than the 60-day sample for both codecs - Bz_GSM goes
from 9.03× to 13.73× at 1 % - because ten years hold far more repetition for LZMA. The
lead over ZFP is 1.55-2.05× at 1 % and 1.38-1.55× at 0.01 %, in line with the spacecraft
envelope and stable across a full solar cycle. Nothing degrades with length, which was
the question worth asking.

**An exponent field of 6 bits buys nothing.** §6.11 ends with a floor: EBITS = 5 pins a
value at the block hull to 2⁻³² of the range, so widening the exponent field looks like
the way to go deeper. It was built as a parallel module and measured on ISS.X:

| Allowed error | EBITS = 5 | EBITS = 6 |
|---|---|---|
| 0.1 % | 10.52× (13 bits) | 10.49× (14 bits) |
| 10⁻⁶ | 3.96× (23 bits) | 3.96× (24 bits) |
| 10⁻⁷ | 3.17× (27 bits) | 3.17× (28 bits) |
| 10⁻⁹ | 2.43× (33 bits) | 2.43× (34 bits) |

Every row costs exactly one extra bit per value and returns the same compressed size.
The floor is not what limits us at any tolerance anyone asked for: at 10⁻⁹ we are six
binary orders above it. The change is therefore **rejected** - a format change that costs
1 bit per value (~4 % at 25 bits) for a benefit no measurement shows. It stays a
documented option for a future format that needs 10⁻¹² or finer, not a change to this one.

**Attitude, honestly.** §6.12 reports LVLH quaternions derived from real state vectors.
We do not have real slew telemetry, and the first attempt to fill that gap was a
synthetic held-then-slew profile - which compressed to 250× and told us nothing except
that LZMA likes piecewise-constant signals. It was deleted rather than published. The
claim stands where the data is: real-derived, near-static attitude only.

### 6.14 Long spacecraft series, and the exponent stream that should not exist

**Year and decade.** Every orbital channel in §6.10 is a 24-hour window, so nothing there
says how the ratio behaves over a cruise. Three longer real series, same codec, same
search, tolerance as a fraction of each channel's span (X channel, ZFP in brackets):

| Series | Points | Step | 1 % | 0.01 % | 10⁻⁶ |
|---|---|---|---|---|---|
| Parker | 8785 | 1 h | 25.69 (7.77) | 7.81 (4.74) | 4.50 (3.19) |
| Moon | 8785 | 1 h | 17.84 (7.12) | 6.16 (4.61) | 3.89 (3.06) |
| Voyager1 | 3654 | 1 d | 66.44 (6.21) | 38.06 (4.08) | 10.65 (3.17) |

Two readings, one of them a warning to ourselves. Parker over a full year holds 25.69×
at 1 % and 7.81× at 0.01 % - in line with its 24-hour window, so a year of heliocentric
motion does not change the picture. Voyager 1 over **ten years** reads 66.44×, and that
number is real but easy: at one-day steps a deep-space cruise is a near-linear ramp, the
easiest signal in the paper. It is quoted to show that length helps both codecs (ZFP goes
from 7.3× to 6.2× while we go from 19.4× to 66.4×) and not as a typical result.

**The exponent stream, measured and rejected.** §6.11 assumed the exponent field is
nearly constant at tight tolerance, and that separating it into its own run-length-coded
stream would therefore be nearly free. The assumption is testable without writing a
format: unpack the codes, re-pack side / exponent / mantissa as three blobs, compress
each, and compare the sum with the compressed whole.

| Channel | Tolerance | Whole base | Split | Exponent part | Split vs whole |
|---|---|---|---|---|---|
| ISS.X | 1e-02 | 3384 | 3600 | 2964 | +6.4 % |
| ISS.X | 1e-03 | 6320 | 6532 | 4608 | +3.4 % |
| ISS.X | 1e-05 | 13864 | 13968 | 5464 | +0.8 % |
| GOES16.X | 1e-02 | 824 | 984 | 708 | +19.4 % |
| GOES16.X | 1e-03 | 1344 | 1512 | 936 | +12.5 % |
| GOES16.X | 1e-05 | 2588 | 2720 | 964 | +5.1 % |
| Moon.X | 1e-02 | 892 | 1048 | 756 | +17.5 % |
| Moon.X | 1e-03 | 1420 | 1580 | 964 | +11.3 % |
| Moon.X | 1e-05 | 2708 | 2840 | 992 | +4.9 % |
| Voyager1.X | 1e-02 | 376 | 524 | 340 | +39.4 % |
| Voyager1.X | 1e-03 | 580 | 740 | 432 | +27.6 % |
| Voyager1.X | 1e-05 | 1276 | 1452 | 592 | +13.8 % |

Every row is *worse*, from +0.8 % to +39.4 %. The reason is in the third column: the
exponent is not constant at all. `d` sweeps the whole taper inside a block - some values
sit near the hull and need a large `k`, others sit mid-range and need a small one - so
the exponent planes carry 2 964 of the 3 384 base bytes on ISS.X at 1 %, more than the
mantissa. There is nothing to run-length code away, and splitting only costs the three
streams their separate overheads and their shared context.

So the last open idea from the bit accounting is closed, and closed by measurement. The
format stays as it is.

**Real attitude: still blocked, and now for a stated reason.** A real slew profile needs
mission attitude telemetry. What was tried: ESA Swarm (dissemination host unreachable
from this environment, and the archive requires EO Sign-In), GFZ ISDC (redirects to a
registration wall), and NAIF SPICE. NAIF is reachable and a planetary orientation kernel
is small enough to ship, but a planetary body is not a slew either - the Moon turns
0.55°/h with libration of ±0.03°. A spacecraft CK with manoeuvres exists for missions
like MRO or LRO, but each needs a per-mission kernel chain of tens to hundreds of
megabytes plus a SPICE install, and none of it is in this repository. Until that lands,
§6.12's attitude claim stays limited to what real state vectors imply, and this paper
makes no claim about slew-heavy profiles.

### 6.15 The backend, and one container per object

Two knobs that sit outside the codec and were never measured until now.

**The entropy backend.** Every ratio in this paper uses LZMA preset 6. Five backends on
the same streams (ISS.X at 1 %: LZMA-6 19.86× in 2.5 ms, LZMA-9 19.86× in 35.7 ms,
zlib-9 17.73× in 0.7 ms, zstd-19 19.41× in 2.9 ms, brotli-11 20.00× in 16.2 ms) make the
choice look close. The envelope over 30 channels says the same, with one surprise:

| Backend | 1 % | 0.1 % | 10⁻⁵ |
|---|---|---|---|
| lzma6 | 19.37 | 10.77 | 4.97 |
| zlib9 | 17.80 | 9.85 | 4.72 |
| brotli11 | 20.09 | 10.84 | 4.97 |

brotli-11 is the best and LZMA-6 is within 4 % of it, which is why the published numbers
are safe. zlib-9 is *worse* than LZMA-6 on the median even though it won on three of the
four single channels tested - a reminder that four channels is not a sample. Nothing here
changes the format; it changes which library an embedder should reach for: zlib-9 when
throughput matters more than the last 4 %, brotli-11 when it does not.

**One container per object.** Each of the six channels of an object is currently its own
stream with its own header, compressed separately. Concatenating them and compressing
once costs nothing at the format level and lets the backend see all six:

<!-- table:container begin -->
| Object | 1 % BZT (ZFP) | 0.1 % BZT (ZFP) | 0.01 % BZT (ZFP) | lead at 1 % / 0.1 % / 0.01 % |
|---|---|---|---|---|
| ISS | 29.20 (13.04) | 13.70 (8.71) | 7.48 (5.59) | 2.24× | 1.57× | 1.34× |
| GOES16 | 21.15 (11.42) | 11.83 (7.90) | 7.20 (5.57) | 1.85× | 1.50× | 1.29× |
| Parker | 31.13 (17.62) | 15.91 (10.94) | 9.24 (7.13) | 1.77× | 1.45× | 1.30× |
| Moon | 16.48 (12.00) | 9.56 (8.19) | 6.24 (5.69) | 1.37× | 1.17× | 1.10× |
| Voyager1 | 36.72 (15.37) | 19.35 (8.94) | 12.59 (6.15) | 2.39× | 2.16× | 2.05× |
<!-- table:container end -->

Per-channel numbers become object numbers: ISS 20.01× → 29.65×, Voyager 24.46× → 37.62×
(`python3 -m bztx.multi_channel`). Two things keep this honest. First, ZFP is given the same
advantage twice over - the 6×N array is compressed in one call with each channel
normalised to its own span, which is the only way a single tolerance is meaningful across
channels measured in km and km/s, and its output is then wrapped in the same backend as
ours. ZFP gains from the normalised call on Moon (7.60× per channel → 8.11×) and loses on
Voyager 1 (4.99× → 3.61×, where the 6×N block padding costs it), so the container is not a
free win for either codec.
Second, the gain is not uniform: it is largest where the channels are correlated (GOES16
+64 %, Voyager +54 %) and smallest where they are not (Parker +18 %, Moon +25 %).

The recommendation is therefore a container change, not a codec change: **one object, one
compressed container of six streams**. It is worth 18-64 % over per-channel files for
both codecs, and more for us than for ZFP.

**Attitude: the LRO kernel, and exactly where it stops.** The previous attempt stopped at
"no public slew telemetry". It got further than that this time:

* `lrolc_2009173_2009182_v05.bc` (4.67 MB) and `lro_frames_2014049_v01.tf` (46 KB) were
  downloaded from NAIF and opened with spiceypy 8.4.
* The file is a real CK: six segments, instruments −85600 / −85610 / −85620, reference
  frame code 3, and unit-norm quaternion records - the first one reads
  q = (0.9998949, −0.0143481, 7.197×10⁻⁵, −0.0020936), |q| = 1 to 10⁻¹².
* The official reader fails: `ckgpav` raises CSPICE(KERNELVARNOTFOUND) for
  `SCLK_DATA_TYPE_85`. NAIF's LRO area ships only `ck/`, `fk/` and `ik/` - there is no
  `sclk/`, and the PDS mirror paths tried return 404.
* Reading the records without SCLK is not safe either: the record length differs between
  segments (5, 7 and 8 doubles), so a heuristic extractor produced only 15.7 % valid
  records.

So the data exists, is verified real, and is one kernel short of usable. That is the
honest state: **no slew claim**, and a reproducible note of what would unblock it (an
`SCLK_DATA_TYPE_85` kernel for LRO, or any mission whose NAIF area ships its SCLK).

**This item is now closed.** Three sessions tried three routes - Swarm, GFZ and NAIF - and
the last one produced verified real quaternions but no reader. Nothing further is planned
unless a mission ships its SCLK next to its CK; the paper does not claim, imply or
estimate anything about slew-heavy attitude.

### 6.16 The container, shipped

§6.15 measured the container as an experiment. It is now a file format -
`bztx/container.py`, with a CLI:

```
python3 -m bztx.container encode data/orbital/ISS.npz -o iss.bzto --tol 1e-2
python3 -m bztx.container decode iss.bzto -o iss.npz
```

The layout before compression is `"BZTO" | version | channels | tolerance | header |
payload`, where the header carries each channel's name, sample count, span and stream
length, and the payload is the streams back to back. The whole thing is compressed once,
so the backend sees every channel. Tolerance is relative to each channel's own span,
which is the only way one number can mean anything across km and km/s.

Measured through the shipped path (best of LZMA-6 and brotli-11, ZFP's 6×N call in
brackets):

| Object | 1 % | 0.1 % | 0.01 % |
|---|---|---|---|
| ISS | **29.20** (6.69) | **13.70** (5.14) | **7.48** (3.78) |
| GOES16 | **21.15** (6.91) | **11.83** (5.28) | **7.20** (3.97) |
| Parker | **31.13** (7.60) | **15.91** (5.91) | **9.24** (4.41) |
| Moon | **16.48** (8.11) | **9.56** (6.02) | **6.24** (4.42) |
| Voyager1 | **36.72** (3.61) | **19.35** (3.11) | **12.59** (2.62) |

These are 0.1-6 % below the numbers in §6.15, and the difference is the container's own
JSON header sitting inside the compressed stream: for GOES-16 at 1 % the stream is about
2 kB, so a 400-byte header costs 5 %. That is the honest price of a self-describing file,
and it is still a large win over per-channel files.

The format also checks itself: `encode_object` decodes every channel before returning and
raises if any value broke its bound, and `decode_object` refuses a foreign magic, an
unknown version, a truncated payload or a channel whose sample count does not match the
header. Three tests in `tests/` cover the roundtrip, the bound and the rejections.

## 7. Vectors and memory

**Vectors** (`bztx/vector.py`, 4 000 × 128-dim, 100 queries, cosine, recall@10 against exact):

| Method | bytes/vector | bits/dim | recall@10 | norm err |
|---|---|---|---|---|
| float32 | 512 | 32.0 | 1.000 | 0 |
| **bzt16** (1 hull bit + bfloat16 of d) | 288 | 18.0 | 0.999 | 9.7e-05 |
| int8 per-dimension | 128 | 8.0 | 0.988 | 5.9e-04 |
| PQ 8×256 (weak baseline) | 8 | 0.5 | 0.210 | 2.8e-01 |

bzt16 is 1.8× smaller than float32 with recall 0.999, but **int8 is 2.25× smaller again** at
recall 0.988. The product-quantisation baseline was trained with only 6 Lloyd iterations and is
far below published PQ numbers; it is reported for completeness and **excluded from conclusions**.
RaBitQ is not implemented (**blocked**).

**Memory** (`bztx/memory.py`, synthetic attention, 2 048 tokens × 64 dim, 32 queries):

| Variant | B/token | bits/value | output rel err | top-1 agreement | `1−p_max` rel err |
|---|---|---|---|---|---|
| float64 | 512 | 64.0 | 0 | 1.000 | 0 |
| float32 | 256 | 32.0 | 2.9e-08 | 1.000 | 1.0e-09 |
| bzt32 (block 1024) | 257 | 32.1 | 5.2e-08 | 1.000 | 1.5e-09 |
| bzt16 (block 32) | 160 | 20.0 | 2.2e-03 | 1.000 | 7.8e-05 |
| int8 per-dim | 64 | 8.1 | 8.1e-03 | 1.000 | 2.9e-04 |

No model, no perplexity, no MMLU — the table only measures what the storage format controls.
The deep-residual regime (`1−p_max ≈ 1e-8`) is **not reachable** with synthetic attention: the
softmax computed in float64 saturates (`1−p_max` hits 0) before storage matters. To test the BZT
claim there, the softmax must be computed *in* the reduced format. That is future work, and until
it exists this report makes **no claim about attention quality**.

---

## 8. Adaptive engine

`bztx/adaptive.py` computes six features per block (byte entropy, sparsity, lag-1 autocorrelation,
relative difference magnitude, distinct ratio) and selects a codec by a documented rule table,
logging the reason. Result: **chosen/oracle = 0.873** (the selector loses 13 % against an oracle
that knows the answer) at a selection cost of **0.001 ms** per block.

| Block kind | Chosen | Oracle | Gap |
|---|---|---|---|
| smooth | bzt_fy_lossy | bzt_fy_lossy | 1.00 |
| noise | bzt_fy_lossy | bzt_fy_lossy | 1.00 |
| sparse | lzma_raw | lzma_raw | 1.00 |
| drift | lzma_raw | lzma_raw | 0.84 |
| steps | bzt_fl_lossless | lzma_raw | 0.53 |

The cost of selection is negligible; the quality of the rules is not good enough yet (the
integer-like `steps` block should go to lzma). This is a `partial` module with a concrete next
step, not a finished product.

---

## 9. Security and reproducibility

| Test | Cases | Accepted | Unexpected exceptions | Max time |
|---|---|---|---|---|
| random bytes, lossless | 3 000 | 0 | 0 | < 1 ms |
| random bytes, lossy | 3 000 | 0 | 0 | < 1 ms |
| truncated prefixes, lossless | 600 | 0 | 0 | < 1 ms |
| truncated prefixes, lossy | 600 | 0 | 0 | < 1 ms |
| single-byte mutations, lossless | 1 528 | 0 | 0 | < 1 ms |
| single-byte mutations, lossy | 1 472 | 0 | 0 | < 1 ms |
| hostile headers (2^63 count, block=0, bad version) | 4 | 0 | 0 | 0.008 ms |
| random bit patterns (NaN payloads, subnormals) | 2 000 | bit-exact roundtrip | — | — |

Before CRC32 was added, 1 280 of 1 528 mutations were silently accepted — the fuzzer found the
bug, the fix is in the stream format, and the table above is post-fix.

Two further defects in this repository's own new code were found by its own tools and are
disclosed here: the takum reference encoder mis-encoded residuals below `2e-9` (a carry across
`ℓ = 0` did not flip the direction bit, so `x = 1−1e-9` decoded as `0.6065`), caught by Figure 1;
and `bzt32_encode` was not monotone (M13). Both are fixed and the tables above are post-fix.

Reproducibility: every experiment writes JSON with the exact command, seed and inputs. `--quick`
reruns the P0 set in ~11 s, the full set in ~31 s on 4 cores. No RNG without a fixed seed.

---

## 10. BZT-X module status

| Module | Status | Evidence | Missing |
|---|---|---|---|
| BZT-Core (mixed-radix pack) | **completed** (existing `codecs/`) | M9, M10 | — |
| BZT-R / BZT-30 / BZT-L | **completed with defects** | M1–M9 | M6 (NaN), M4 (ring bound), M7 |
| BZT-R32 | **completed** | M11, M12 | ordered key (fixed, M13) |
| BZT-Float (lossless + bounded lossy) | **completed** | tests, fuzz | rate knob, bit-shuffle |
| BZT-Compression (fixed-rate) | **partial** | §6.1 | superseded by BZT-2L for general data |
| **BZT-2L (two-layer)** | **completed** | §6.2–6.3, 16 tests | native kernel (blocked) |
| **BZT-RealData (OMNI2)** | **completed** | §6.4 | more channels; SPICE/SatNOGS still blocked |
| BZT-Adaptive | **partial** | §8, gap 0.873 | better rules, per-block oracle |
| BZT-Vector | **partial** | §7 | RaBitQ, GPU kernel |
| BZT-Memory | **partial** | §7 | real model, softmax in reduced format |
| BZT-AI (training) | **blocked** | — | no GPU, no model, no budget |
| **BZT-Compute (C kernel + OpenMP)** | **partial** | §6.5–6.6, byte-identical, 4 threads | SIMD, GPU |
| BZT-Nav | **blocked** | — | SPICE/SatNOGS data not yet wired |
| BZT-Security | **completed** | §9 | — |
| BZT-Quantum | **blocked** | — | no device, no simulator budget |

---

## 11. Company scenarios (summary)

Full documents in `docs/en/BZT_X_PROPOSALS.md`. Nothing here implies contact with, or acceptance
by, any company.

| Company | Problem | BZT answer | Measured | Status |
|---|---|---|---|---|
| SpaceX | telemetry downlink | BZT-2L | **7.74× vs ZFP 6.08×** (Bz GSM, 1 %); 8.15× on flow speed | real OMNI2 data, 60 days |
| xAI | KV cache / confidence channel | bzt16 / bzt32 | 20 bits/value at 7.8e-5 residual error | synthetic attention only |
| Tesla | sensor + vector memory | bzt16 | 18 bits/dim, recall 0.999 | synthetic vectors only |
| — | any 1-D telemetry | BZT-2L | 267× on counter-like, 18.9× on smooth synthetic | measured |
| Neuralink | time-series compression | BZT-FL | 1.40× on smooth signals | no neural data used |

---

## 12. Prior art and the novelty position

| Piece of BZT | Closest prior art | What is actually new |
|---|---|---|
| hull (distance to boundary) | tapered precision: posit (2017–2022), takum (2024, arXiv:2408.10594), tekum (2512.10964) | the **explicit boundary** as the encoded quantity, with a proven residual bound |
| pack many digits into one cell | mixed-radix / enumerative coding, rANS (2612.05965), Set Shaping Theory (2606.16746, contested) | nothing new; the packing is standard and should be cited as such |
| ring coding | subnormal / tapered ladders, logarithmic number systems (2401.17184) | the ring index is a log-scale ladder on the residual |
| two-layer residual | EBCC v0.2 (2510.22265), ZFP, SZ3 | not yet implemented here |
| block range | MX / microscaling (2611.32873, 2612.32523) | the element is a hull code instead of fp4/fp8 |
| "no information loss near the boundary" | — | **holds only for `\|n\|` small** (M4, M5); needs the pair interface |

The defensible novelty claim is narrow: *a 32-bit format that bounds the relative error of the
residual `1−x` independently of the distance to the boundary, with a monotone key variant, and a
measured comparison against posit32, linear/linear-log takum32 and float32/16/8.*

---

## 13. What would falsify this

1. A 4-byte format with a better threshold table than §4 — e.g. a takum variant with a
   boundary-aware exponent coding. **Test it, do not assume.**
2. A pipeline where storage quality does not matter at all (already partly true, §5).
3. Real telemetry where sensor noise at `1e-6` relative swamps the codec error — then §6's
   advantage disappears.
4. A hardware implementation showing the decode cost is prohibitive. Decode is 2 shifts, 1 mask,
   1 float multiply-subtract; an estimate is **not** a measurement and is not given here.

---

## 14. O'zbekcha xulosa

**Nima o'lchandi va nima o'zgarmadi:**

- **BZT-R32 haqiqatan ham 4 baytda `1−x` ni cheksiz kichik bo'lganda ham saqlaydi.** Chegara
  jadvali: `1−x` ning 1 % xatosi BZT-R32 da `3.6e-15` da boshlanadi — bu float64 bilan bir xil,
  lekin 4 baytda. posit32 va takum32 da `7.7e-8`, float32 da `2.1e-6`.
- **takum32 bizdan bu vazifada o'tmadi** (7.7e-8). Bu birinchi to'g'ridan-to'g'ri o'lchov.
- **Akkumulyatsiya da'vosi qaytarib olindi.** 10^9× farq faqat "saqlash" o'lchovi edi; haqiqiy
  hisoblashda farq ~3× (5.4e-11 vs 1.5e-10), va stochastic rounding ham shunga yetadi.
- **Drift da'vosi ham qaytarib olindi:** 0.5 dan pastda BZT-R32 binary32 bilan bit-identik.
- **Siqishda ustunlik yo'q:** zfp ba'zi ma'lumotlarda yutadi (sparse 6.27× vs 1.99×), biz
  orbitada yutamiz. Ikki qatlamli rejim hali yozilmagan.
- **3 ta jiddiy xato topildi va tuzatildi:** checksum yo'qligi (1280/1528 buzilgan bayt jimgina
  qabul qilinardi), monotonlik (kalit sifatida saralab bo'lmasdi), NaN/Inf da yiqilish (hali
  tuzatilmagan, hujjatlashtirilgan).
- **O'lchanmagan:** GPU, CUDA, kvant, real LLM, real telemetriya, real vektor bazasi.

**P1 bajarildi — ikki qatlamli BZT-2L va real ma'lumot:**

- **BZT-2L yozildi:** baza qatlami (blok `lo/hi` + taperli hull kodi: 1 tomon + 5 eksponent +
  m mantissa), qoldiq qatlami (chegaradan oshgan qiymatlar uchun to'liq 32-bit kod), bit-plane
  shuffle + LZMA/Zstd + CRC32. 400 satr, 4 ta yangi test.
- **Sintetik (50 000 qiymat, bir xil xatoda):** telemetriya **18.93×** (zfp 4.00×, o'sha xatoda
  4.66×), orbita **46.61×** (zfp 2.49×), gps **15.40×** (zfp 3.28×), counter **267×** (zfp 2.92×).
  Yutqazadigan joylar ham bor: sparse 1e-6 da 6.02× (zfp 7.10×), weights 1e-6 da 2.31×
  (zfp 3.03×), random 1e-6 da 1.69× (zfp 2.39×).
- **Real ma'lumot — NASA/GSFC OMNI2, 2024, 60 kun, 1440 soat:** Bz GSM **7.74×** (zfp 6.08×),
  oqim tezligi **8.15×** (zfp 6.00×), proton zichligi **7.55×** (zfp 5.98×) — uchtasida yutdik;
  oqim bosimi 8.16× (zfp **9.11×**) — yutqazdik. 1e-5 da Bz da zfp yutadi (3.12 vs 2.80).
- **Real ma'lumotda qoldiq:** Bz da float32 3.75e-7 → BZT **5.40e-8** (6.9×), tezlikda
  9.34e-7 → **5.63e-8** (16.6×). Bosimda farq yo'q — chunki qiymatlar 0.5 dan pastda yotadi va
  BZT-R32 binary32 bilan bit-identik (T2 teoremasi real ma'lumotda tasdiqlandi).
- **Tezlik da'vo qilinmaydi:** BZT-2L NumPy'da, ZFP C+SIMD — biz ~50× sekinroq. Native kernel
  hali yozilmagan (bloklangan).

**P2 (native yadro) bajarildi:**

- **`bztx/native/bzt2l.c`** — 400 satr C, tashqi bog'liqlik yo'q, Python bilan **bayt-aniq**
  moslik (testlar buni har safar tekshiradi).
- **Tezlik:** yadro 127 MB/s kodlash, 225 MB/s ochish (Python 31.7 / 21.4 — ya'ni **4× va 10×**
  tez). ZFP: 296 / 243.
- **Uchdan-uchiga (0.1 % xato, 1 mln qiymat):** telemetriya **25.96×** (zfp 5.33×), counter
  **5797×** (zfp 6.42×), random **6.80×** (zfp 4.66×). Ochish tezligi endi raqobatbardosh
  (348–439 MB/s vs zfp 427–497), kodlash esa LZMA tufayli 5–20× sekin.
- **Topilgan xato:** `-march=native` `u*rng + lo` ni FMA ga birlashtirib, oxirgi bitni
  o'zgartirardi. Shuning uchun `-ffp-contract=off -fno-fast-math`; bayt-aniqlik testi shu bilan
  ushlab turiladi. "Bit-exact" da'vosi bu bayroqsiz ma'nosiz.

**P3 (yadro tezligi va o'ram) bajarildi:**

- **Bayt-darajali bit qadoqlash:** har bit uchun xotirani o'qish-yozish o'rniga 8 kod → 1 bayt.
  Natija: 1 oqimda 127 → 164 MB/s.
- **OpenMP:** qadoqlash samolyotlar (planes) bo'yicha, ochish qiymat bo'laklari bo'yicha
  parallellashtirildi. 4 oqimda yadro **224/347 MB/s**. Birinchi urinishda ochishni ham
  samolyotlar bo'yicha parallellashtirdim va u **poyga** berdi — xato 600× ga sakradi, benchmark
  darhol ko'rsatdi.
- **Ikki rejim:** `fast` (zstd-3) va `ratio` (lzma-6). 0.1 % xatoda, 1 mln qiymat:
  telemetriya **19.53× @ 366/671 MB/s** (ZFP 5.33× @ 420/432), counter **1349× @ 624/911**
  (ZFP 6.42×), random **6.62× @ 341/671** (ZFP 4.66×).
- **Tuzatilgan da'vo:** v1.2 dagi "5–20× sekin kodlaydi" faqat LZMA rejimiga tegishli edi.
  zstd-3 bilan farq 8–13 % (ikki to'plamda), uchinchisida esa biz tezroqmiz.

**P4 (blok o'lchami) bajarildi:**

- **Blok — eng katta tutqich.** Kodlovchi endi blokni ham qidiradi (`encode_best`), 1024 da
  qotib qolmaydi. 1 % xatoda: telemetriya 18.91 → **31.89×** (+69 %), gps 15.34 → **32.39×**
  (+111 %), sparse 20.60 → **26.83×** (+30 %), weights +8 %, random +5 %. Uzun silliq
  qatorlar 16384 ni, counter kabi rampalar 1024 ni, qisqa OMNI2 kanallari 512 ni tanlaydi.
  Narxi: 100k qiymat uchun 2–15 s qidiruv (oflayn, dekoder o'zgarmaydi).
- **Rad etilgan ikkita gipoteza, raqamlar bilan:**
  (1) *per-blok bit kengligi* (format v2) — segmentlash bilan yuqori chegara o'lchandi:
  oqim bosimi 7.76 → 6.04× (**yomonroq**), 8 segment umuman chegaraga sig'madi. Sarlavha va
  segment normalizatsiyasi adaptivlik yutug'idan qimmat. Qilinmadi.
  (2) *8-bitli baza* — 7.76 → 4.05× (**yomonroq**), qoldiqlar portlaydi.
- **Yangi xato topildi va tuzatildi:** `residual=False` bo'lganda sarlavha `nres` yozardi-yu,
  qoldiq yozilmasdi → dekoder "truncated residual header" berardi. Bu xato `try/except` ostida
  yashiringan edi; endi test bilan qulflangan.
- **Ochiq qolgan:** oqim bosimi (P_dyn) 1 % da ZFP 9.11× vs biz 7.76× (−17 %); 0.01 % da teng
  (4.33 vs 4.34). Buni faqat per-blok eksponent hal qiladi — bizda yo'q.

**P5 (real kosmik apparat ma'lumoti) bajarildi:**

- **Manbalar:** NASA/JPL Horizons (Parker, Voyager 1, Oy) + SatNOGS TLE → SGP4 (ISS, GOES-16).
  Jami **5 obyekt, 30 kanal**, 3 xil orbital rejim. Har bir fayl uchun SHA-256 saqlanadi,
  `python3 -m bztx.orbital` qayta yuklab tekshiradi.
- **Ma'lumot xatosi topildi:** JPL'da `25544` — bu **asteroid Renerogers**, ISS emas. "ISS" deb
  kodlaganimda 2×10⁸ km li yoy chiqdi. Orbital radiuslar tekshirilgandan keyingina ishlatildi
  (ISS 6 785–6 803 km @ 7.66 km/s, GOES-16 42 150 km @ 3.08 km/s).
- **Ish diapazoni o'lchandi** (30 kanal medianasi, §6.11 tuzatishlaridan keyin): ruxsat etilgan
  10⁻² da BZT/ZFP **2.65×**, 10⁻³ da **1.86×**, 10⁻⁴ da **1.39×**, 10⁻⁵ da **0.76×**,
  10⁻⁶ da **0.54×**. Ya'ni **kesishish 10⁻⁴ va 10⁻⁵ orasida**: undan yumshoqroq talabda biz
  yutamiz, qattiqroqda ZFP yutadi. Sabab strukturaviy: bizning baza bitni blok oralig'i bo'ylab
  bir tekis sarflaydi.
- **Ikki xil taqqoslash ajratildi:** bir xil *ruxsat etilgan* xatoda 1.4–1.8× kichikroqmiz;
  bir xil *erishilgan* xatoda esa ZFP 1.5× yaxshi (u o'z byudjetini to'liq sarflamaydi).
  Ikkalasi ham JSONda — qaysi biri muhimligi talabning shartnoma yoki maqsad ekaniga bog'liq.
- **float32 ga nisbatan:** uning o'z xatosida biz 0.88× (ya'ni float32 o'rnini bosa olmaymiz).
  BZT-2L — 10⁻⁴ va undan yumshoq byudjetlar uchun kodek, float32 almashtiruvchisi emas.

**P6 (bit hisobi va ikkita chuqur xato) bajarildi:**

- **Bit hisobi** (`bitacct.py`) oqimni 4 bo'lakka ajratib o'lchadi: 10⁻⁷ da baza 8 %, **qoldiq
  101 %**. Ya'ni qattiq talabda hamma baytni qoldiq yeydi — besh-olti bayt har bir nuqtaga.
- **1-xato:** `frexp(0) = (0.0, 0)` tufayli `d = 0` (har bir blokning **min va maks** qiymati)
  0.5 bo'lib dekodlanardi — ya'ni oraliqning yarmi xato. Qoldiq qatlami buni yashirgan, shuning
  uchun 28 test o'tib ketgan. Endi `d = 0` taxirlikning eng yuqorisida kodlanadi (xato 2⁻³²).
- **2-xato:** yaxlitlash toshib ketganda (`k + 1`) **noto'g'ri tomonga** siljirdi; `d = 0.4995`
  0.125 bo'lib dekodlanardi. Endi `k - 1`.
- **Ikkalasi Python va C da tuzatildi**, kernel hali ham **bayt-bayt mos** (5 576 611 bayt).
  Yangi testlar: ekstremallar aniqligi, carry yo'nalishi, 240 holatli chegara testi.
- **Ta'siri:** 1 % da 13.07 → **19.37×** (+48 %); telemetriya 18.91 → **38.28×** (blok 1024),
  **55.04×** (16384); oqim bosimi 7.76 → **10.32×** — ZFP ning OMNI2 dagi oxirgi 1 % ustunligi
  ham yopildi (u 9.11×).
- **Rad etilganlar qayta o'lchandi:** 4 segment 6.71× (bitta oqim 10.32×), 8 segment chegaraga
  sig'maydi; 8-bitli baza 5.15× (9 bit 7.16×). Ikkalasi ham qilinmadi.
- **Ochiq qolgan:** 10⁻⁵ dan qattiqroq talab uchun qoldiqni float32 o'rniga **ikkinchi zich
  qatlam** bilan almashtirish kerak (format v2, hali yozilmagan). Shu sababli 10⁻⁵ dan pastda
  da'vo qilmaymiz.

**P7 (qidiruv chegarasi, bo'shliqlar, kvaternionlar) bajarildi:**

- **Uchinchi xato — va eng kattasi:** `encode_best` bitni 9–18 da qidirardi, format esa 25 dan
  yuqorisini rad etardi. Ya'ni "keng baza" varianti **umuman sinalmagan**. 25 bitning kvanti
  2⁻²⁰ — undan qattiqroq hamma narsa qoldiq qatlamiga tushardi. v1.5 dagi "kesishish" va uning
  "strukturaviy sababi" — bu kodekning emas, **qidiruvning** chegarasi edi.
- **Tuzatish:** chegara 40 bitga ko'tarildi, qidiruv esa **bisection** (xato bitga monoton) +
  qo'shnilarni tekshirish + qoldiq oynasi. 400 nuqtali Oy yoyida **to'liq brute-force bilan
  aynan bir xil** konfiguratsiyani topadi. ≤25 bitli eski oqimlar avvalgidek dekodlanadi.
- **Yangi diapazon (30 kanal medianasi):** 10⁻² da 2.65×, 10⁻³ da 1.86×, 10⁻⁴ da 1.39×,
  10⁻⁵ da **1.32×**, 10⁻⁶ da **1.27×**, 10⁻⁷ da **1.18×** — **kesishish yo'q**, hamma joyda
  yutamiz. float32 ning o'z xatosida **0.69×** (ya'ni 31 % kichik) — endi float32 o'rnini
  bosa olamiz.
- **Bo'shliqlar (real ISS, 10 s):** uzluksiz 19.86× → 50 % yo'qotishda 12.78× → 90 % da 7.72×.
  ZFP ustidagi farq 2.69× dan 1.34× ga tushadi — silliqlikni yo'qotish ikkalasiga ham tegadi.
- **Kvaternionlar (real ISS holatidan LVLH, |q| = 1 ± 10⁻¹²):** 1 % da 18–29×, ZFP 7–8×.
  **Ochiq aytaman:** bu nadir-pointing apparat uchun deyarli statik orientatsiya, ya'ni oson
  holat; slew-li profil qiyinroq bo'lardi. Ko'rsatilgani — normalangan 4-vektor kodek uchun
  alohida holat emas.

**P8 (o'n yillik OMNI2, 6-bitli eksponent, attitude halolligi) bajarildi:**

- **O'n yillik OMNI2** (2015–2024, har bir kanalda ~87 000 soat, SPDF, har bir faylning
  SHA-256 si saqlangan): 1 % da Bz_GSM **13.73×** (zfp 7.59), N_p 13.48×, V_sw 13.85×,
  P_dyn **18.07×** (zfp 8.84). Ustunlik 1.55–2.05× — to'liq quyosh sikli bo'ylab barqaror,
  uzunlik bilan **yomonlashmaydi**. Uzoq qator ikkala kodek uchun ham yaxshiroq siqiladi
  (Bz_GSM 60 kunda 9.03× → 10 yilda 13.73×), chunki takrorlanish ko'proq.
- **6-bitli eksponent rad etildi (o'lchov bilan):** EBITS=5 → 6 har bir qiymatga **aynan
  1 bit** qo'shadi va siqilgan hajmni **o'zgartirmaydi** (10.52→10.49, 3.96→3.96, 3.17→3.17).
  Ya'ni 2⁻³² to'sig'i bizni hech qanday talabda cheklamaydi — 10⁻⁹ da undan olti ikkilik
  tartib yuqoridamiz. Format o'zgartirilmaydi.
- **Attitude halolligi:** real slew telemetriyasi yo'q. Birinchi urinish — sintetik
  "ushla-keyin burilish" profili — **250×** berdi, ya'ni LZMA bo'lak-bo'lak doimiy signalni
  yaxshi ko'rishini ko'rsatdi, xolos. U **o'chirildi**, chop etilmadi. Da'vo faqat
  ma'lumot bor joyda: real holat-vektorlardan olingan, deyarli statik LVLH orientatsiyasi.

**P9 (uzoq kosmik qatorlar, eksponent oqimi, attitude blokeri) bajarildi:**

- **Yil va o'n yillik qatorlar:** Parker 2024 (1 soat, 8785 nuqta) 1 % da **25.69×**
  (zfp 7.77), 0.01 % da 7.81×; Oy 2024 1 soat **17.84×** (zfp 7.12); Voyager 1
  **2015–2025, kunlik** 1 % da **66.44×** (zfp 6.21). Oxirgisi **haqiqiy, lekin oson** —
  kunlik qadamda chuqur kosmos qatori deyarli chiziqli; uni tipik natija deb ko'rsatmayman.
  Yil bo'yi Parker 24 soatlik oynasi bilan bir xil — uzunlik rasmni o'zgartirmaydi.
- **Eksponent oqimi rad etildi (o'lchov bilan):** "eksponent deyarli doimiy" degan taxmin
  **noto'g'ri** chiqdi. Blok ichida `d` butun taxirlikni bosib o'tadi, shuning uchun
  eksponent tekisliklari bazaning **eng katta** qismi (ISS.X 1 % da 3384 baytdan 2964).
  Ajratish **hamma holatda yomonroq**: +0.8 % … +39.4 %. Format o'zgarmaydi.
- **Real attitude — bloklangan va sababi aniq yozildi:** ESA Swarm (host bu muhitdan
  javob bermaydi, arxiv EO Sign-In talab qiladi), GFZ ISDC (ro'yxatga olish devori),
  NAIF SPICE (ochiq, lekin sayyora orientatsiyasi slew emas; apparat CK zanjirlari
  o'nlab-yuzlab MB). Shu sababli slew haqida **hech qanday da'vo yo'q** — bu
  to'qima emas, ochiq yozilgan chegara.

**P10 (backend, ko'p kanalli konteyner, LRO kerneli) bajarildi:**

- **Backend solishtiruvi (30 kanal medianasi):** 1 % da LZMA-6 **19.37×**, zlib-9 17.80×,
  brotli-11 **20.09×**; 10⁻⁵ da 4.97 / 4.72 / 4.97. Ya'ni chop etilgan LZMA-6 raqamlari
  **xavfsiz** (eng yaxshisidan 4 % past). Amaliy xulosa: tezlik kerak bo'lsa zlib-9
  (LZMA-6 dan 3–20× tez), sifat kerak bo'lsa brotli-11.
- **Bitta obyekt — bitta konteyner:** 6 kanalni birga siqish **+22…+67 %** beradi
  (ISS 20.37 → **29.16×**, Voyager 24.83 → **41.40×**). ZFP ga ham xuddi shu imtiyoz
  berildi (6×N massiv, har bir kanal o'z oralig'iga normallangan): u ham yutadi
  (Oy 7.55 → 8.11×), lekin biz baribir **1.44–4.36×** oldindamiz. Bu kodek emas,
  **konteyner** o'zgarishi.
- **Attitude: LRO kerneli bilan ancha ilgarilandi, lekin to'xtadi.** NAIF dan
  `lrolc_2009173_2009182_v05.bc` (4.67 MB) va FK yuklandi, spiceypy 8.4 bilan ochildi:
  6 segment, asboblar −85600/−85610/−85620, **|q| = 1 (10⁻¹² gacha)** haqiqiy kvaternionlar.
  Lekin rasmiy o'quvchi `ckgpav` **SCLK_DATA_TYPE_85** ni talab qiladi
  (CSPICE(KERNELVARNOTFOUND)), NAIF ning LRO papkasida esa `sclk/` **yo'q**, PDS yo'llari
  404. SCLK siz o'qish xavfli: yozuv uzunligi segmentlar bo'ylab 5/7/8 — evristika faqat
  15.7 % yaroqli yozuv berdi. Shuning uchun **slew haqida da'vo yo'q** va nima kerakligi
  aniq yozilgan.

**P11 (konteyner kodda, slew yopildi, v2.0) bajarildi:**

- **Konteyner endi format:** `bztx/container.py` — `"BZTO" | versiya | kanallar | talab |
  sarlavha | payload`, hammasi bir marta siqiladi; CLI: `encode` / `decode` / `bench`.
  Chiqarilgan yo'l bo'yicha o'lchandi (LZMA-6 va brotli-11 dan yaxshisi, qavsda ZFP 6×N):
  ISS **29.20** (6.69), Parker 31.13 (7.60), Voyager1 36.72 (3.61), Oy 16.48 (8.11),
  GOES-16 21.15 (6.91) — 1 % da. §6.15 raqamlaridan 0.1–6 % past, chunki **sarlavha ham
  siqilgan oqim ichida** — o'z-o'zini tavsiflovchi faylning halol narxi.
  Format o'zini tekshiradi: inkod har bir kanalni qayta o'qib, chegara buzilsa xato
  ko'taradi; dekod notanish magic/versiya/kesilgan payload ni rad etadi. 3 yangi test.
- **Slew bandi yopildi:** uch sessiya, uch yo'l (Swarm, GFZ, NAIF). Oxirgisi haqiqiy
  kvaternionlarni berdi, o'quvchini bermadi. Boshqa reja yo'q; maqola slew haqida hech
  narsa da'vo qilmaydi, taxmin ham qilmaydi.
- **v2.0:** PDF, zip, `v2.0` teg va release; README ikki tilda (o'zbekcha + inglizcha)
  yangilandi.

**Keyingi yo'nalish (P12):** yangi ish — bu yo'nalish yopilgan deb hisoblanadi.

---

## 15. Reproduce

```bash
pip install numpy matplotlib reportlab pytest numcodecs zfpy
python3 -m pytest bztx/tests -q          # 12 tests
python3 -m bztx.run_all --quick          # audit, math, thresholds, counter-tests, fuzz (~11 s)
python3 -m bztx.run_all                  # + compression, vector, memory, adaptive (~60 s)
python3 -m bztx.rate_distortion          # BZT-2L vs ZFP, rate-distortion (~4 min)
python3 -m bztx.realdat                  # NASA OMNI2 real telemetry (~2 min, sample in data/)
python3 -m bztx.native                   # C kernel vs NumPy vs ZFP (~1 min, needs a C compiler)
cd bztx/native && make bench             # scalar kernel micro-benchmark
python3 tools/md2pdf.py docs/en/BZT_X_FULL.md docs/en/BZT_X_FULL.pdf "BZT-X"
```

Raw numbers: `bztx/results/{audit,mathcheck,thresholds,countertests,compression,vector,memory,security,adaptive}.json`.

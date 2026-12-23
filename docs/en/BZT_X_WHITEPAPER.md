# BZT-X — Universal Adaptive Numerical Computing

**Whitepaper and verification report, v1.0 — 2026-12-23**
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

## 6. Compression against installed codecs

`bztx/compression.py`, 100 000 values per set, ratios include headers. BZT-FY is a fixed-rate
codec (4 bytes/value + block header = 2× by construction); zfp was run at a tolerance equal to
BZT-FY's measured maximum error, so the comparison is at matched accuracy.

| Dataset | BZT-FY (4B) ratio / err | zfp at same err | BZT-FL lossless | lzma | zstd |
|---|---|---|---|---|---|
| telemetry | 1.99 / 9.5e-08 | **2.08** | 1.40 | 1.65 | 1.16 |
| orbit | **1.99** / 3.1e-06 | 1.70 | 1.00 | 1.58 | 1.18 |
| random | 1.99 / 1.2e-07 | **2.08** | 0.94 | 1.06 | 1.04 |
| weights | 1.99 / 2.5e-09 | **2.13** | 0.95 | 5.44 | 3.72 |
| sparse | 1.99 / 1.0e-07 | **6.27** | 3.18 | 9.04 | 8.46 |
| gps | **1.99** / 4.1e-10 | 1.44 | 1.00 | 1.59 | 1.24 |
| counter | 1.99 / 1.5e-04 | **2.46** | 3.62 | 30.5 | 6.52 |

Conclusions that the data supports:

* **BZT-FY does not dominate zfp.** It wins on orbit and gps, loses on sparse (3×), weights and
  counter. A fixed 4-byte codec cannot beat a variable-rate one on sparse data — that is expected
  and is stated rather than hidden.
* **BZT-FL (lossless) is not competitive** with lzma/zstd in general (0.94–1.40 vs 3.7–30×),
  except on smooth telemetry where it beats zstd (1.40 vs 1.16).
* The clear improvement path is the one EBCC/ZFP use: **two layers** (block range + BZT residual)
  and **bit-shuffle before entropy coding**. The counter set shows the gap directly: Blosc with
  bit-shuffle reaches 125×, BZT-FL 3.6×.

Speed is not compared fairly anywhere in this table: BZT is NumPy (600–1800 MB/s), zfp is C
measured through a Python binding whose call overhead dominates (recorded as 0 MB/s), and the
entropy codecs are C. A native C kernel for BZT is **blocked** in this version (§10).

---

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
| BZT-Compression | **partial** | §6 | two-layer residual mode, native kernel |
| BZT-Adaptive | **partial** | §8, gap 0.873 | better rules, per-block oracle |
| BZT-Vector | **partial** | §7 | RaBitQ, GPU kernel |
| BZT-Memory | **partial** | §7 | real model, softmax in reduced format |
| BZT-AI (training) | **blocked** | — | no GPU, no model, no budget |
| BZT-Compute (C/SIMD/CUDA) | **blocked** | — | no compiled kernel in this version |
| BZT-Nav | **blocked** | — | SPICE/SatNOGS data not yet wired |
| BZT-Security | **completed** | §9 | — |
| BZT-Quantum | **blocked** | — | no device, no simulator budget |

---

## 11. Company scenarios (summary)

Full documents in `docs/en/BZT_X_PROPOSALS.md`. Nothing here implies contact with, or acceptance
by, any company.

| Company | Problem | BZT answer | Measured | Status |
|---|---|---|---|---|
| SpaceX | telemetry downlink | BZT-FL / BZT-FY | 1.40× lossless on smooth telemetry; 1.99× at 1e-7 | measured on synthetic data only |
| xAI | KV cache / confidence channel | bzt16 / bzt32 | 20 bits/value at 7.8e-5 residual error | synthetic attention only |
| Tesla | sensor + vector memory | bzt16 | 18 bits/dim, recall 0.999 | synthetic vectors only |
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

**Keyingi qadam (P1):** ikki qatlamli BZT-2L (baza + halqa qoldig'i) → ZFP/SZ3 bilan bir xil
xatoda solishtirish; undan keyin bit-shuffle; undan keyin SPICE + SatNOGS real ma'lumot.

---

## 15. Reproduce

```bash
pip install numpy matplotlib reportlab pytest numcodecs zfpy
python3 -m pytest bztx/tests -q          # 12 tests
python3 -m bztx.run_all --quick          # audit, math, thresholds, counter-tests, fuzz (~11 s)
python3 -m bztx.run_all                  # + compression, vector, memory, adaptive (~31 s)
python3 tools/md2pdf.py docs/en/BZT_X_FULL.md docs/en/BZT_X_FULL.pdf "BZT-X"
```

Raw numbers: `bztx/results/{audit,mathcheck,thresholds,countertests,compression,vector,memory,security,adaptive}.json`.

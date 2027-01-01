# Bekzodjon Theory — summary for reviewers

**Author:** Bekzodjon Xamroqul o'g'li Xudoyberdiyev, independent researcher, Uzbekistan
**Date:** 23 December 2026 · **Version:** 6th edition (181 pp., in Uzbek)
**Code, data, full text:** github.com/bekzodjhan/Bekzodjon-Teoriyasi · **Contact:** bekzodjhan@gmail.com

## 1. What the work is

A theory of **packing multi-digit numbers into a single cell**, and its working implementation.
A number is written as a **core + ring**: a core index, plus a ring encoding the distance to
the next boundary (`0.99 → 0.999 → 0.9999`); when the ring closes, a new core begins. One cell
— one token, one index — therefore addresses a whole window of values: `100 000 000 000 ..
1 999 999 999 999` is 1.9·10¹² values, i.e. 41 bits. Three layers are built on this idea:

| Layer | What it is | Location |
|---|---|---|
| **B-codec** | lossless bit-packing of arbitrary integers | `impl/bcodec.py` |
| **B-number / B-cell / B-token** | the notation layer | `impl/notation.py` |
| **BZT-R32 / BZT-F** | a 32-bit numeric *format* (not a compressor) | `docs/en/MATH_CORE_en.md` |

## 2. The specific, checkable claim

For a random 14-digit integer the codec uses **5.50 bytes** where JSON uses 13.89 (2.53×), and
it is **also the fastest** decoder among the methods compared (1.39 M values/s in Python). The
information-theoretic bound is 5.40 bytes (43.2 bit); the codec sits at 44 bit, i.e. within 2 %
of the bound. On structured data (sequential IDs, timestamps, low-cardinality columns) the
saving is 3.4×–11×. On the format side, BZT-R32 spends the otherwise unused float32 sign bit as
a "side" flag and stores the distance to 1 instead of the value, which yields a **uniform
relative error bound** `|d̂ − d| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶) over the whole domain at **no extra bit**.

## 3. What is proved (12 theorems, each with a short proof)

| # | Statement |
|---|---|
| I1 | The (side, distance) representation is unique for every `x ∈ [0, 1)` |
| I2 | `\|d̂ − d\| ≤ 2⁻²⁴·d` for all `d ∈ [2⁻¹²⁶, 0.5]`, independent of the exponent; `≤ 2⁻¹⁵⁰` below `2⁻¹²⁶` (corrected — the relative form does not extend into the subnormal range; see MATH_CORE §I2) |
| I3 | float32's relative error on the same quantity is `2⁻²⁵/d` and diverges as `d → 0` |
| I4 | The optimal switching threshold is exactly `d = 0.5` (from `2⁻²⁴ = 2⁻²⁵/d`) |
| I5 | No extra bit is needed: the code count stays 2³¹ |
| I6 | Any lossless code for `M` equiprobable values needs ≥ log₂M bits; BZT-30 overhead 0.34 % |
| I7 | Merging two adjacent rings costs ≥ 2.32 bits |
| I8 | The 64-bit order key `K(x)` is strictly monotone, with no jump at `x = 0.5` |
| I9 | A key built from `(s, d)` resolves remainders to 2⁻⁶⁴; binary64 stops at 2⁻⁵³ |
| I10 | Drawing 30 bits as a 5×6 grid gives no compression (a bijection is a permutation) |
| I11 | Exact recovery: if `d < 2⁻²⁹`, BZT-R32 rebuilds a binary64 value with zero error (Sterbenz) |
| I12 | Absolute and relative accuracy cannot both be equalised in 32 bits; fixed32 and BZT-R32 cross at `d = 2⁻⁹ ≈ 0.00195` |

All proofs use only IEEE-754 rounding rules, Sterbenz's lemma and counting — deliberately, so
that they can be checked in an afternoon.

## 4. What is measured (logs and CSVs in `experiments/`)

| Measurement | Result |
|---|---|
| Random 14-digit integers vs JSON / gzip / xz / varint / Elias delta / Golomb-Rice | 13.89 → **5.50 B** (2.53×), fastest decode |
| Sequential IDs and timestamps / 200k records with 1000 distinct values | 11.0× / 8.71× |
| BZT-30 fixed-window format vs `uint32` | 4.00 → **3.75 B** (−6.25 %); C kernel 95.2 M writes/s, 84.6 M reads/s |
| BZT-R32 vs fixed32 near 1 / on uniform data | **22× more accurate** / fixed32 86× more accurate |
| Learned arithmetic model vs empirical entropy | within 1–3 % |

## 5. What is not claimed

- **Not** a universal 10× compressor: 2.5× is a physical limit, and 10× exists only where the data has structure.
- **Not** a replacement for float32: BZT-R32 wins only near a boundary (residuals, probabilities, normalised ratios).
- **Not** peer-reviewed, formally verified, or tested on HPC / QPU: measurements come from a 4-core VPS and a small sandbox.
- **Neuro-BZT is a hypothesis**; its earlier concept code is broken (`abs()` loses the sign), so no accuracy claim is made for neural weights.

## 6. What I am asking for

1. **Check the mathematics** (12 theorems, `docs/en/MATH_CORE_en.md`). If a proof is wrong I want to know first, and I will retract the claim in the next edition.
2. **Reproduce one measurement** on your hardware — any result is acceptable, including a negative one.
3. **Tell me where it breaks.** A named domain where the format cannot be used is worth more to me than a compliment.

## 7. Where to look

- Repository, 16-language README, code and 58 tests: `github.com/bekzodjhan/Bekzodjon-Teoriyasi`
- The part I ask you to check — 12 theorems in English: `docs/en/MATH_CORE_en.md` · book (181 pp.): `releases/tag/v6.0`

# Review of the existing BZT work — findings

Scope: every BZT artefact in `bekzodjhan/Bekzodjon-Teoriyasi` (checked out as the parent
directory of this package) plus the handoff document `BZT-CE32_tadqiqot_handoff.docx`.
Nothing was deleted. The two files this review leans on most are copied verbatim into
`archive/` with their provenance.

## 1. What was read

| path | what it is | state |
|---|---|---|
| `v2-yadro-halqa/bzt3/ring.py` | the "nucleus–ring" codec in its most complete form (integer nucleus + decimal ring depth + ring mantissa) | readable, 137 tests green |
| `v2-yadro-halqa/bzt2/`, `v2-yadro-halqa/tests/` | earlier V2 form and its tests | green (8) |
| `codecs/bzt30.py`, `codecs/bztl.py`, `codecs/__init__.py` | V3-era codecs with the 0.9 ring trigger | green (14) |
| `bench/formats.py` | float32 / posit8/16/32 reference codecs used for the repo's own benchmarks | green (15) |
| `bztx/` (audit.py, mathcheck.py, countertests.py, rate_distortion.py, …) | the repository's own audit suite | green (42) |
| `impl/` (bcodec.py, bpack.c, compare.py, …) | C-assisted BZT implementation | green (58) |
| `BZT-CE32_tadqiqot_handoff.docx` | the research handoff: V2/V3 history, the 0.900001 → 0.9 defect, §5.6 cancellation table, the A21/A22/A23 idea | claims partially reproducible, see §4 |

Total prior-art tests re-run before touching anything: **137 passed**
(15 + 8 + 14 + 42 + 58), 0 failed. The old code is therefore not broken; it is *unproven*
where it matters.

## 2. Defects found (each has an executable test in `tests/test_prior_art_bugs.py`)

### F-01 — `bench/formats.py::posit_encode` destroys the sign of negative posits
`encode` builds the word as `sign | regime | …` and then shifts left by `nbits`, pushing the
sign bit out of the 32-bit word: `posit_encode(-1.0)` returns a value `>= 2^32` and
`posit_decode` of it returns `+1.0`. Every negative posit measurement produced with that
function is wrong. Also unshifted: `posit_encode(1.0, 32, 2) == 0x40000000`, so positive
values are correct and the repo's positive-value benchmarks stand.
**Fixed in this work** by writing an independent posit32 decoder (`bzt_ce32/posit.py`) and
validating it against the published posit8/posit16 tables
(`tests/test_posit_vectors.py`), not against the broken function.

### F-02 — the handoff document's `-1e-7` bound violation does not reproduce
The document (§5.6) reports `error 1.0e-16 > bound 5.0e-17` for `-0.0000001`. Against the
archived `v2-yadro-halqa/bzt3/ring.py` the value encodes as `(-1, RING, k=6, m=1e6)` and
decodes to `-1e-7` with an error of `4.5e-24` — inside the bound. The numbers in the
document came from a local V3 file that is **not** in the repository, so they cannot be
verified and must not be quoted as measurements.

### F-03 — `ring.bits()` ignores both the ring and the nucleus, so the "ring bits shrink" test is vacuous
`tests/test_bzt3.py::test_ring_bits_shrink` asserts that deeper ring codes report fewer bits.
`bits()` counts 1 + 4 + ring-mantissa bits and never looks at the ring index or the nucleus,
so the assertion holds for *every* input. It proves nothing. It also ignores the nucleus
width: `encode(2^40 + 0.999)` reports 49 bits while the nucleus alone needs 41.

### F-04 — the ring bound is unreachable when the nucleus is large
`max_abs_error` promises `0.5 * 10^-(p+k+1)`, which for `n = 1e9, k = 6` is `5e-14`; the
decoder materialises a binary64 whose ulp at `1e9` is `1.19e-7`. A binary64 input cannot
even carry a residual that small (`101 - 1e-15 == 101.0`). This is the same defect the
repository's own `bztx/mathcheck.py` reports as M4/M5 — it was known, and it is the reason
the new design stores the residual in its **own field** instead of recomputing `1 - f`.

### F-05 — the documented V2 layout cannot store `1.0000001`
The document's V2 (`1 sign + 16 nucleus + 5 ring + 10 mantissa`) spends 10 bits on the
decimal fraction, so the fraction grid is ~1e-3: `1.0` and `1.0000001` produce the same
code. Reconstructed from §7 of the document (the file itself is not in the repo) and
asserted in `tests/test_prior_art_bugs.py`.

### F-06 — the three V3 variants described in the document do not exist in the repository
`V3a 1|3|6|12|10`, `V3 1|4|6|11|10`, `V3b 1|5|6|10|10` appear only in the document. The
repository's `codecs/` has the 0.9-trigger decimal codec, which is a different design.

## 3. What the old designs got right (kept in the new specification)

1. **The nucleus matters.** Storing the integer part and a residual gives an absolute error
   that does not grow with magnitude. This is the one idea worth keeping, and §4.4 of
   `SPECIFICATION.md` proves why an alternative (residual only) cannot work.
2. **A graph of error against the gap** rather than a single number — the new
   `results/near_integer_by_gap.csv` is the same question answered with exact arithmetic.
3. **An honest audit culture**: `bztx/audit.py` and `mathcheck.py` already check error
   bounds against measured values, and they already found F-04. The new package keeps that
   discipline (every bound in `SPECIFICATION.md` has a test).

## 4. Reproducibility audit of the handoff document

| document claim | reproducible here? | measured |
|---|---|---|
| `-1e-7` breaks its bound (1.0e-16 > 5.0e-17) | **no** | 4.5e-24, inside the bound (F-02) |
| `0.900001` encodes identically to `0.9` | **no code to run** (V3 file absent) | layout argument only (F-06) |
| `123.456` loses 12 decimal digits | **partially** | the 10-bit ring mantissa does quantise the fraction to ~1e-3 (F-05) |
| "ring bits shrink for deeper rings" | **vacuous** | `bits()` ignores the ring (F-03) |
| the integer part is preserved without cost | **no** | the 16-bit nucleus caps at 65535, and at `1e9` the residual is unreachable (F-04, F-05) |
| V2/V3 exist as described | **no** | only V2 (`bzt2/`) and the 0.9 codec are in the repo (F-06) |

Consequence for this project: **none of the document's accuracy numbers were reused.** All
numbers in `results/` were produced by the scripts in `benchmarks/` on this machine, with
exact rational arithmetic as the reference (`docs/design-decisions.md` D-1).

## 5. Things deliberately *not* done

* No old file was edited or deleted. The old suites still pass (137 tests).
* No claim is made that the old code is "wrong" as a whole: it is unproven in the places
  listed above, and F-01 is a plain coding bug in a benchmark helper, not in the codec.
* No attempt was made to reverse-engineer the missing V3 file from the document's tables;
  that would have produced a straw man to compare against.

---

## Second iteration (0.2.0) — defects found while building the fast path

### F-07 — the reference encoder compared rounded differences, so ties were resolved wrongly

`bzt.c` used `fabs(a - v)` on doubles to choose between the BODY and ring candidates. Two
candidates can decode to the *same* double while having different exact errors, so the
comparison became a coin flip decided by parity. Reproductions (all four now agree with the
exact `Fraction` reference):

```
x = 74.000000000098709   old: 0x12800002   exact: 0x12800001   (r = 1 has the smaller error)
x = 105.00000000014143   old: 0x1A4036FE   exact: 0x1A403700   (the value is exactly representable!)
x = 61.000000000159737   old: 0x0F405F43   exact: 0x0F405F44
```

Scale: 4,760 of 1.6e6 random in-zone values were affected. Fixed by comparing exact dyadic
residues with 128-bit integer arithmetic (`err_cmp` in `csrc/bzt.c`, residue arithmetic in
`csrc/bzt_fast.c`), and `results/exhaustive.csv` was regenerated: **0 non-canonical codes**
over all 4 x 2^32 codes, where the old build reported 4,760-class errors on sampled codes.

### F-08 — underflow returned `BODY|0` instead of the canonical zero

For an underflowing value (`|x|` below the smallest subnormal of A22/A23) `af_encode`
returned `(BODY << 29) | 0 = 0x20000000`, which decodes to `+0` but is *not* the canonical
zero code and breaks `encode(decode(c)) == c`. Fixed: underflow returns `0x00000000`
(`0x80000000` for negative). Found by the C fast-path self-test, which compares two
independent implementations over 1.6e6 values.

### F-09 — the "BZT is faster" hypothesis does not survive a fair measurement

The first iteration compared a Python `Decimal` prototype against a C float32 cast and
reported "34x slower". A fair comparison (same process, same compiler, same arrays, warmed
up, median of 7 repetitions, `results/speed_fair.csv`) says:

* encode: float32 0.89 ns, posit32 6.93 ns, A21-fix 8.34 ns, A21H 42.2 ns;
* decode: float32 0.89 ns, posit32 3.60 ns, A21-fix 3.67 ns, A21H 8.60 ns;
* exact dot: **A21 `acc46` 3.57 ns and exactly 0 error**, posit32 5.96 ns (5.4e-14),
  Kulisch on float32 28.1 ns (exact), float32 sequential 0.89 ns (6.9e-6).

So the format loses on scalar encode/decode and wins only on exact accumulation. That is the
claim the repository now makes, and it is the one the CSVs support.

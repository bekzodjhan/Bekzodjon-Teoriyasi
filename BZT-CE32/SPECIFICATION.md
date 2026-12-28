# BZT-CE32 — numerical format specification

Status: **normative for `bzt_ce32` v1.0.0.** Every formula below is implemented in
`bzt_ce32/` and covered by a test in `tests/`. Bounds marked "proved" are derived in §9 and
measured in `results/`.

Notation: `s` = sign bit, `c` = class field, `M` = stored significand bits, `E` = stored
exponent bits, `F` = ring-code bits, `N` = nucleus bits, `b` = exponent bias, `u` =
fractional part of `|x|` inside its integer cell, `d = min(u, 1-u)` = gap to the nearest
cell end. `F(x)` = "the value decoded from the code of x".

---

## 1. Scope

| name | family | purpose | relation to prior art |
|---|---|---|---|
| **BZT-P24** | IEEE-compatible | speed, range, hardware compatibility, the honest baseline | **bit-identical to IEEE-754 binary32**; no new layout is claimed |
| **BZT-A21** | adaptive (BODY + RING) | 32-bit budget spent by magnitude regime: uniform absolute precision in a bounded integer zone, relative precision outside | new layout |
| **BZT-A22 / A23** | adaptive parameter variants | 7/22 and 6/23 scale/significand splits of the same machine | new layout |

Baselines implemented in the same package for a like-for-like comparison: `Q16.16` (§11),
`posit32 es=2` (§12).

**What P24 is not.** P24 stores exactly the 32 bits of IEEE-754 binary32 and decodes them by
the IEEE rule. It is not a new number format and must never be reported as more accurate
than binary32. The BZT contribution attached to P24 is an **arithmetic mechanism** (§10.2):
an exact binned accumulator that makes dot products and reductions correctly rounded and
order-independent. It is measured separately from the format.

---

## 2. Common header

Bits are numbered 31 (most significant) … 0.

```
bit 31      : s   sign, 0 = +, 1 = -
bits 30..29 : c   class
```

| c | name | meaning |
|---|---|---|
| `00` | **RING** | anchored zone `1 <= |x| < 2^N`, uniform-in-cell grid |
| `01` | **BODY** | general binary floating value (all other magnitudes) |
| `10` | **INF** | signed infinity |
| `11` | **NaN** | not-a-number |

The class order `RING < BODY < INF < NaN` is chosen so that numeric order is bit order for
positive codes (§8). This swaps the preliminary labels of the handoff document
(`00 BODY / 01 RING`); the swap is required by §8 and is the only deviation from the
document's preliminary bit map.

Both A-formats are one machine with a parameter vector `(E, M, grid, N, F)`:

| format | E | M | b | N | F | RING zone | BODY relative bound |
|---|---|---|---|---|---|---|---|
| A21 | 8 | 21 | 127 | 7 | 22 | `[1, 128)` | `2^-22` |
| A22 | 7 | 22 | 63 | 6 | 23 | `[1, 64)` | `2^-23` |
| A23 | 6 | 23 | 31 | 5 | 24 | `[1, 32)` | `2^-24` |

Always `3 + N + F = 32` and `3 + E + M = 32`.

---

## 3. BODY class (c = 01)

Field map: `s | 01 | Efield (E bits) | frac (M bits)`. Let `t = frac / 2^M` and
`E_MAX = 2^E - 1`.

**Decode** (exact, dyadic):

```
Efield == 0             : value = (-1)^s * 2^(1-b) * t                 (subnormal)
1 <= Efield <= E_MAX-1  : value = (-1)^s * 2^(Efield-b) * (1 + t)       (normal)
Efield == E_MAX         : reserved -> decodes as (-1)^s * INF           (§7)
```

**Encode**: for `x != 0`, `k = floor(log2 |x|)`, `y = |x| / 2^k ∈ [1,2)`.

1. If `k < 1-b` (subnormal range): `frac = RNE(|x| / 2^(1-b-M))` clamped to `[0, 2^M-1]`,
   `Efield = 0`. If `frac == 2^M` continue as normal with `Efield = 1, frac = 0`.
2. Else `Efield = k + b`; if `Efield > E_MAX-1` → **overflow**, code `±INF` (§7).
3. `frac = RNE((y-1) * 2^M)`; if `frac == 2^M` then `frac = 0`, `Efield += 1`, and if
   `Efield > E_MAX-1` → overflow.

`RNE` = round to nearest, ties to even.

Representable set (A21): subnormals `2^-126 * j/2^21` (`j = 1..2^21-1`); normals
`2^(e-127)*(1+j/2^21)`, `e ∈ [-126, 127]`, `j ∈ [0, 2^21-1]`.

| quantity | A21 | A22 | A23 | float32 |
|---|---|---|---|---|
| max finite | `2^127*(2-2^-21)` | `2^63*(2-2^-22)` | `2^31*(2-2^-23)` | `2^127*(2-2^-23)` |
| min normal | `2^-126` | `2^-62` | `2^-30` | `2^-126` |
| min subnormal | `2^-147` | `2^-69` | `2^-37` | `2^-149` |

---

## 4. RING class (c = 00)

Field map: `s | 00 | nucleus (N bits) | ring code (F bits)`.

```
n = nucleus, 1 <= n <= 2^N - 1
value = (-1)^s * (n + u(r)),   u: [0, 2^F) -> [0, 1) monotone
```

Two grids are specified. The **canonical grid is `hull_flt`** for all three A-formats,
because it is the grid that serves the stated goal of the format (accuracy near integers);
`fix` is kept as `BZT-A21-fix` / `a21_fix` because it is strictly better mid-cell and it is
the only grid whose codes are all representable in binary64 (limitation L-3). The choice is
a measurement, not a preference: see `results/near_integer_by_gap.csv` and
`docs/design-decisions.md` D-2.

### 4.1 `hull_flt` — gap-relative grid (canonical)

The ring code stores the **gap to the nearest cell end** as a truncated binary float, so the
absolute error shrinks with the gap: the closer a value is to an integer, the more precisely
it is stored. This is the mechanism the handoff document calls "yadro-halqa" (nucleus–ring).

```
K  = F - 1                     # bits per half of the ring code
S  = 5                         # gap exponent bits (A21/A22/A23)
m2 = K - S                     # gap significand bits
side = r >> K                  # 0 = below the middle of the cell, 1 = above
j    = r & (2^K - 1)
if side: j = 2^K - 1 - j       # mirror, so that code order stays value order
g = (2^S - 1) - (j >> m2)      # gap exponent, 0 = largest gap
m = j & (2^m2 - 1)
d = 2^-(g+2) * (1 + m / 2^m2)  # d in [2^-(2^S+1), 2^-2)
u = side ? 1 - d : d           # u in (0, 1)
```

`u(0) = 0` exactly (the code `r = 0` is the nucleus itself); all other codes satisfy
`u > 0`. The grid is strictly increasing in `r` and covers `(0, 1)` up to the two holes
`(0, 2^-(2^S+1))` and `(2^-2 ...)` at the cell centre, i.e. the largest unsupported gap is
`2^-(S+2) = 2^-7` wide in the worst case; measured error at the centre is 1.7e-6 for
A21, comparable to binary32 (results/near_integer_by_gap.csv, gap 0.49).

Inverse (encoder side), for `d = min(u, 1-u) > 0`:

```
g = -floor(log2 d) - 2                  # clamp to [0, 2^S - 1]
m = rne( d * 2^(g+2) - 1 , 2^-m2 )      # ties to even, carry into g
j = ((2^S - 1 - g) << m2) | m
r = side ? ((2^K) + (2^K - 1 - j)) : j
```

with `side = u > 1/2`. For `d >= 1/2` the encoder uses `g = 0, m = 2^m2 - 1`.

### 4.1b Error bound (proved in §9.3)

```
|F(x) - x| <= d * 2^-(K-S+1) = d * 2^-(F-S)          (RING, hull_flt)
```

For A21: `|F(x)-x| <= d * 2^-17`. A value 1e-7 away from an integer is stored to ~7.6e-13
absolute, versus 1.2e-7 for binary32 and for the uniform grid.

### 4.2 `fix` — uniform in cell (`BZT-A21-fix`, not canonical)

```
u(r) = r / 2^F
```

Step `2^-F` everywhere in the zone, max absolute error `2^-(F+1)` (A21: 1.19e-7), i.e. the
same bound at 1.5 and at 127.5. Every code is exactly representable in binary64.

### 4.3 `hull_log` — pure logarithmic gap grid (studied, rejected)

```
d = 0.5 * 2^(-J*(q+1)/2^K)
```

Rejected: it needs a `2^x` per encode, it gives the same relative precision on the gap as
`hull_flt` while costing an extra bit of code space at the cell centre, and it is not
monotone under integer rounding of `q`. Not implemented in the shipped package (only in
`archive/` notes and the handoff document); it is listed here so the rejection is on record.

### 4.4 Why the nucleus must be stored (the document's open problem)

> **Proposition 1.** If a class stores only `d = |x - n|`, then `k1 + d` and `k2 + d` share
> a code for every `k1 != k2`, so the decoder cannot separate them and one of the two has
> absolute error `>= |k1-k2|/2`. A useful format must store the nucleus (or an exponent
> from which it is recoverable). With 32 bits and 3 header bits this forces `N + F = 29`,
> which is the A21/A22/A23 table: `N` buys range, `F` buys uniform precision.

Storing the nucleus is the whole mechanism: inside `[n, n+1)` no exponent is spent, so the
absolute step is the constant `2^-F` instead of the growing `ulp(x) ≈ |x| * 2^-M` of any
sign-exponent-significand layout. This is a fixed-point claim, not a ring claim; §9.3
proves the bound.

---

## 5. Special values

| value | encoding | note |
|---|---|---|
| `+0` | `0x00000000` | BODY `Efield=0, frac=0`; RING `n=0` never encodes |
| `-0` | `0x80000000` | sign preserved, `signbit` differs, numeric compare equal |
| `+INF` | `0x40000000` | `c=10`, payload zero |
| `-INF` | `0xC0000000` | |
| `NaN` | `0x7FFFFFFF` canonical `+NaN` | every `c=11` code decodes to NaN |
| `-NaN` | `0xFFFFFFFF` | only from sign-propagating arithmetic (§10.3) |

---

## 6. Deterministic class selection

```
x == 0            -> +0 / -0
|x| = INF         -> INF
x = NaN           -> canonical NaN
1 <= |x| < 2^N    -> RING   (dense zone wins)
otherwise         -> BODY   (|x| < 1 or |x| >= 2^N)
```

`2^N` is exactly representable in BODY, so the zone is half-open and selection is
unambiguous. The encoder rounds to nearest inside the selected class **and also considers the
nearest BODY code of a value inside the zone**, keeping whichever is closer (tie → RING);
this is what makes rounding monotone at the zone boundary (§8, §9.1).

BODY also decodes values inside `[1, 2^N)` (non-canonical codes). The decoder is total.

---

## 7. Total decode contract

`decode(code)` is defined for all `2^32` codes and never raises:

| class / condition | decoded value | canonical? |
|---|---|---|
| BODY, `Efield = E_MAX` | `±INF` (duplicates the INF class) | no — reserved code, re-encodes to INF class |
| RING, `n = 0` | `±u(r)`, value in `[0,1)` | no — the encoder emits BODY there |
| BODY with `1 <= |x| < 2^N` | the BODY value | no — the encoder prefers RING (it is at least as accurate) |
| INF, payload != 0 | `±INF` | no — canonical INF is payload 0 |
| NaN, any payload | `NaN` (payload not preserved) | no — canonical NaN is `0x7FFFFFFF` |

The encoder therefore emits a strict subset of the code space; **every value it emits is
canonical** (`encode(decode(c)) == c`). This was verified for all 2^32 codes of A21, A21-fix,
A22 and A23 (`results/exhaustive.csv`, 0 non-canonical among the resolvable canonical
codes); the codes skipped there are exactly the ones that binary64 cannot represent
(limitation L-3) and they are canonical in exact arithmetic (verified in
`tests/test_roundtrip.py` for n up to 40 and in `tests/test_boundaries.py`).

## 8. Ordering

**Rounding is monotone**: `x1 < x2  =>  F(x1) <= F(x2)` for every pair of reals, including
across class boundaries (tested on random and adversarial pairs).

**Raw code order is *not* sortable**, and this is a proved property of the design, not a bug:

> **Proposition 2.** BODY covers `[0,1) ∪ [2^N, inf)` — one class owns two disjoint magnitude
> ranges — while the class field is a monotone function of the code. A value just below 1
> therefore has a larger code than a value at 2 although it is smaller. Any format with a
> ring zone (RING = `[1, 2^N)`) is therefore not bit-sortable. Removing the zone
> (RING = `[0, 2^N)`) would make it sortable and would destroy the relative accuracy near
> zero: a value of 1e-7 would quantise to the 2^-22 grid, a 240% error.

What *is* guaranteed, and verified over all 2^32 codes (`csrc/exhaustive.c`):

* inside each class the raw code order is the numeric order (for the negative half with the
  sign bit set, ascending codes give descending values);
* the signed sort key

```
key(c) = c | 0x80000000        if c <  0x80000000
key(c) = ~c & 0xFFFFFFFF       if c >= 0x80000000
```

is monotone in value **within a class**, so a sort by `(class rank, key)` is exact.

A test asserts the counter-example (`test_bit_sortability_is_impossible_with_the_ring_zone`)
so the limitation cannot be lost.

---

## 9. Error bounds (proved)

### 9.1 BODY
*Normal.* For `2^(e-1) <= |x| < 2^e`, `ulp = 2^(e-M)`, `RNE` gives
`|F(x)-x| <= ulp/2 = 2^(e-M-1)`, so the relative error is `<= 2^-M` and the sharp constant
at the bottom of a binade is `2^-(M+1)`. Rounding a value that sits just below `2^e` may
carry into `2^e`, which is still the nearest representable value (± its ulp/2).
*Subnormal.* Spacing `2^(1-b-M)`; absolute error `<= 2^(1-b-M-1)`; relative error is
unbounded as `|x| -> 0`; values below `2^(1-b-M-1)` flush to `±0`.
*Overflow.* `|x| > maxfinite + ulp/2` encodes `±INF` (documented, never a silent wrap).

### 9.2 RING `fix`
`|F(x) - x| <= 2^-(F+1)` for every `x` with `1 <= |x| < 2^N`, **independent of magnitude**:
`A21: <= 5.96e-8` at 1.0, at 17.3, at 127.9 — while float32's half-ulp grows from `2^-24` to
`2^-17` over the same range. Relative error `<= 2^-(F+1)/|x|`, and `<= 2^-(F+1)/d` in terms
of the gap `d` to the nearest cell end.

### 9.3 RING `hull_flt`
For a gap `d` in `[2^-(g+2), 2^-(g+1))` the stored gap has `m2 = K-S` fractional bits, so
the step is `d * 2^-m2` and

```
|F(x) - x| <= d * 2^-(K-S+1) = d * 2^-(F-S)          (A21: d * 2^-17)
```

which vanishes with `d`: the error is **proportional to the distance to the nearest
integer**. The relative error on the gap is `2^-(K-S+1) = 2^-17` for every gap
`>= 2^-(2^S+1) = 2^-33`. Consequences, both measured (`results/near_integer_by_gap.csv`):

* gap `1e-7`: `1.5e-13` absolute, 6.8e5 times better than binary32 (1.0e-7);
* gap `0.49`: at `1.49` the hull grid is `2.3e-7` against binary32's `9.5e-9` (24x worse);
  at `127.49` it is `1.7e-6` against `2.1e-6` (slightly better). Worst case over the zone is
  `1.7e-6`, i.e. at most 24x worse than binary32 and never worse than 2.1e-6.

The theorem is *conditional on the grid*: the bound holds for `fix` too, with `d` replaced
by `1`.

### 9.4 Why no format wins everywhere
> **Proposition 3 (rate allocation).** Among monotone maps `[0,∞) -> 32-bit codes` the
> minimum of `E[(x-F(x))^2]` under a density `p` is attained by the Panter–Dite compander,
> whose point density is `lambda(x) ∝ p(x)^(1/3)`. A layout is optimal for one prior only:
> uniform codes for a flat prior over a bounded interval (the RING zone), a `1/x` density
> for a log-uniform prior (the float range). No fixed 32-bit layout minimises error for
> every prior, so "beats float32" without naming the input distribution is not well posed.

This is why the results in `results/` are per-distribution tables, not one headline number.

### 9.5 The decomposition of the 32 bits

A21 spends 3 header bits (sign + class) and 29 payload bits. Splitting the payload between
nucleus and ring is the only free parameter:

| format | N | F | uniform step in zone | zone | relative precision outside | max finite |
|---|---|---|---|---|---|---|
| A21 | 7 | 22 | 2^-22 (max err 2^-23 fix, `d*2^-17` hull) | [1,128) | 2^-21 | 3.4e38 |
| A22 | 6 | 23 | 2^-23 (max err 2^-24 fix, `d*2^-18` hull) | [1,64) | 2^-22 | 1.84e19 |
| A23 | 5 | 24 | 2^-24 (max err 2^-25 fix, `d*2^-19` hull) | [1,32) | 2^-23 | 4.29e9 |

Measured (`results/accuracy.csv`, `near_integer_by_gap.csv`): A23 equals binary32 exactly in
`[0,1)` (same 24-bit significand) and is 2x better in the zone up to 32; A21 trades that for
13x the zone width. None of them wins on log-uniform data: the taper means a value like
`1e-12` spends most of its significand on the regime.

---

## 9.6 What is *not* proved

* That A21 is better than posit32 for any workload. In `[-1,1]` posit32 is 10x better at
  max relative error (`results/accuracy.csv`: 2.2e-8 vs 2.3e-7) because its precision follows
  the exponent; over `10^-12 .. 10^12` A21 is 15x better (2.4e-7 vs 3.6e-6) because posit32
  spends regime bits on every extra exponent while A21 keeps a fixed scale field. Neither
  wins universally.

* That A22/A23 are drop-in replacements. On `10^-12 .. 10^12` they overflow (`1.0` relative
  error) because their maximum finite is 1.8e19 / 4.3e9.
* That the hull grid is better than the uniform grid in general. It is better by
  10^3..10^6 for gaps below 0.01 and worse by 2..18 for gaps above 0.05.
* That the format is efficient in hardware. No silicon exists; the C numbers in
  `results/speed_native.csv` are a software implementation (`-O2`, no SIMD).

---

## 10. Arithmetic

### 10.1 Definition
An operation is **correctly rounded**: compute the exact real result `r` from the exact
operand values, return `F(r)` (round to nearest, ties to even). Consequences: error
`<= 0.5 ulp` by construction; the result does not depend on the order of the steps inside
one operation; the only error is the final rounding. The reference implementation uses exact
rational/integer arithmetic (`bzt_ce32/arithmetic.py`), so this is a specification, not an
approximation.

### 10.2 P24 exact accumulator (the BZT mechanism)
Storage stays IEEE binary32; reductions are accumulated exactly:

* a finite binary32 is `m*2^e`, `|m| < 2^24`, `e ∈ [-149, 104]`;
* a product is `m*2^e`, `|m| < 2^48`, `e ∈ [-298, 208]`;
* the accumulator is a signed integer window over `2^[-320, 240]` (4096 bins of 64 bits, or
  one 384-bit integer in the C path), exact while `|count| < 2^40`;
* one final `RNE` rounding produces the result.

Bound: the result is the correctly rounded sum of the exact products (error `<= 0.5 ulp` of
the exact sum) for every `n` and every ordering, whereas the sequential binary32 sum only
guarantees `n*u*Σ|a_i b_i|`.

### 10.3 Special-value rules
NaN propagates and keeps the sign of the first NaN operand; `INF + (-INF) = NaN`;
`0*INF = NaN`; `x/0 = ±INF` for `x != 0`; `0/0 = NaN`. Overflow saturates to `±INF`;
underflow flushes to `±0` with the sign kept. Arithmetic never emits a reserved code except
the canonical NaN.

---

## 11. Baseline Q16.16
`s | int (16) | frac (16)`, value `= code_signed / 2^16`, two's complement over all 32 bits.
Step `2^-16`, absolute error `<= 2^-17 = 7.62939453125e-6`, range
`[-32768, 32767.999984741]`. Overflow **saturates** (no wrap, no INF, no NaN — the reason
Q16.16 is a baseline, not a candidate).

## 12. Baseline posit32, es = 2 (Posit Standard 2022)
`s | regime | es=2 exponent | fraction`; regime `k>=0` is `k+1` ones then a zero, `k<0` is
`|k|` zeros then a one; value `= (-1)^s * 2^(4k+E) * (1+f)`. `maxpos = 1.3292279957849160e36`,
`minpos = 7.52316384526264e-37`, single `NaR` at `0x80000000`, no `±INF`. Validated against
the published posit8/posit16 vectors (`tests/test_posit_vectors.py`), including the sign
path, which is broken in this repository's `bench/formats.py` (`docs/findings.md`, F-01).

---

## 13. Bit-budget summary

| format | sign | class | scale | significand | zone step | BODY rel. bound | max finite |
|---|---|---|---|---|---|---|---|
| float32 | 1 | – | 8 | 23 (+1 implicit) | – | `2^-24` | `3.4028235e38` |
| P24 | 1 | – | 8 | 23 (+1) | – | `2^-24` | `3.4028235e38` |
| A21 | 1 | 2 | 8 / 7 | 21 / 22 | `2^-22` (fix) / `d*2^-17` (hull) | `2^-21` | `3.4028237e38` |
| A22 | 1 | 2 | 7 / 6 | 22 / 23 | `2^-23` (fix) / `d*2^-18` (hull) | `2^-22` | `1.8446744e19` |
| A23 | 1 | 2 | 6 / 5 | 23 / 24 | `2^-24` (fix) / `d*2^-19` (hull) | `2^-23` | `4.2949673e9` |
| Q16.16 | 1 | – | – | 16 | `2^-17` everywhere | – | `32767.99998` |
| posit32 es=2 | 1 | – | regime | variable | – | `2^-28` at 1 | `1.329228e36` |

The two class bits cost A21 exactly two significand bits against float32 — the price of the
RING zone. That price is measured in `results/accuracy.csv`.

Concrete range (all measured from the code, not derived by hand):

| format | max finite | min normal | min subnormal | zone |
|---|---|---|---|---|
| P24 | 3.4028235e38 | 1.1754944e-38 | 1.4012985e-45 | – |
| A21 | 3.4028235e38 | 1.1754944e-38 | 5.6051939e-45 | [1, 128) |
| A22 | 1.8446744e19 | 2.1684043e-19 | 5.1698788e-26 | [1, 64) |
| A23 | 4.2949673e9 | 9.3132257e-10 | 1.1102230e-16 | [1, 32) |
| Q16.16 | 32767.99998 | 1.5258789e-05 | 1.5258789e-05 | – |
| posit32 es=2 | 1.3292280e36 | 7.5231638e-37 | 7.5231638e-37 | – |

Note the subnormal step of the A-formats is `2^-(M-1-bias)` with the *BODY* significand, so
A21 keeps binary32's subnormal grid while A22/A23 lose 7/8 bits of it — the price of the
wider RING zone.

---

## 14. Conformance

```
python3 -m pytest tests -q                 # unit + property tests
python3 benchmarks/accuracy.py --quick     # -> results/accuracy.csv
python3 benchmarks/speed.py --quick        # -> results/speed.csv
make -C csrc check                         # exhaustive 2^32 decode + bit-exactness
```

---

## 15. Known limitations (measured, not hypothetical)

* **L-1 — bit-sortability is lost.** Proposition 2, §8. Sorting needs `(class rank, key)`.
* **L-2 — no hardware.** Every speed number is a software implementation. `p24` encode and
  decode compile to a single instruction; A21 encode is ~63 ns and decode ~14 ns on the
  reference machine (`results/speed_native.csv`). Nothing here is a claim about silicon.
* **L-3 — the finest hull binades are below binary64 resolution.** For a nucleus `n` with
  `2^e <= n < 2^(e+1)`, a gap `d` is only recoverable from a `double` when
  `d >= 2^(e-34)`; deeper codes are canonical in exact arithmetic but not representable in
  binary64. Counted per format in `results/exhaustive.csv` (`below_double_resolution`). This
  is the same class of defect that makes the old ring codec's bound unreachable
  (`docs/findings.md` F-04) — it is inherent to a residual-plus-nucleus split when the
  decoder materialises a machine float, and a fixed-point or integer API avoids it.
* **L-4 — the zone is bounded.** `1e8 + 0.1` is outside `[1,128)` and falls back to BODY,
  where A21 has fewer significand bits than binary32 (21 vs 23). Measured in
  `results/accuracy.csv` (`uniform[-100,100]`: A21 max rel 2.4e-7 vs P24 1.2e-7).
* **L-5 — arithmetic is not fast in the prototype.** Exact rational operations cost
  ~1e5 ns in Python. The C path (`add(via double)+encode`, 87 ns) is the realistic software
  cost and it is still ~20x slower than a hardware FMA. Only the exact accumulator
  (31 ns/term, 34x slower than a hardware dot product) is close to usable.
* **L-6 — NaN payloads are not preserved.** One canonical NaN (`0x7FFFFFFF`), as the
  handoff document specifies.

## 16. Conformance of the *claims*

Every quantitative claim in this file is produced by a script in `benchmarks/` and stored in
`results/`. If a number here disagrees with `results/`, `results/` wins and the file is
wrong. Nothing in this specification is stated as "better than float32" without the
distribution it applies to.

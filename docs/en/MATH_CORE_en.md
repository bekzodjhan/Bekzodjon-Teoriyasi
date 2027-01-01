# Bekzodjon Theory — mathematical core

**English translation of the mathematical part of the book.**
Source: 6th edition, unified volume (2026), which contains the 5th edition *Yadro va halqa*
("Core and ring") as an appendix — chapters 1–3 and the twelve theorems I1–I12 of part II.
Page references are to the 5th edition inside that volume.

**Author:** Bekzodjon Xamroqul o'g'li Xudoyberdiyev
**Translator's note:** this is a faithful translation of the definitions, the format
specification and all twelve theorems with their proofs. Prose commentary of the original is
kept where it states a claim; repetitions and asides are omitted. Notation is unchanged.

---

## Chapter 1 · Model

### Two parts of a number

Every real number can be split into an integer part and a fractional part. Let the number be
`x`, its **core** `n` the integer part, and its **fraction** `f`:

```
x = n + f,    n = ⌊x⌋,    0 ≤ f < 1.
```

Introduce a third quantity, the **distance to the boundary**:

```
d = 1 − f.
```

`d` measures how close the number is to the next integer. If `x = 2.99` then `n = 2`,
`f = 0.99`, `d = 0.01`: the number is one percent away from 3. If `x = 2.5` then `d = 0.5`:
the number is exactly between two integers.

Why this quantity? Because much of what is measured in science and engineering *is* `d`:
`1 − v/c` for a particle near the speed of light, time dilation over one day, a neuron's
decay coefficient, the failure probability of a quantum algorithm — all are distances below
one. These numbers live near 1, and that is exactly where the ordinary floating-point format
loses most of its accuracy.

### Rings

Group the numbers by the size of `d`. Call the following interval the **k-th ring**:

```
H_k = (1 − 10⁻ᵏ, 1 − 10⁻⁽ᵏ⁺¹⁾],    k = 1, 2, 3, …
```

That is, `H₁ = (0.9, 0.99]`, `H₂ = (0.99, 0.999]`, and so on. Numbers in the first ring are
ten times further from the boundary than numbers in the second. The ring number `k` is the
decimal order of the distance.

### What the ring is not

- **Not a new numeral system.** The value of the number does not change; only the way it is
  stored changes.
- **Not a compression algorithm.** The number of bits does not decrease (theorem I6).
- **Not a new arithmetic.** Addition, multiplication and comparison are performed with
  ordinary floating-point rules. The format acts only at the storage stage.

### Definition 1.1 (ring notation)

The ring notation of a number `x ∈ [0, 1)` is the pair `(s, d)` with `s ∈ {0, 1}`,
`0 ≤ d ≤ 0.5` and

```
x = d      if s = 0,
x = 1 − d  if s = 1.
```

`s` is called the **side**, `d` the **remainder**.

The bound `0.5` is not arbitrary: it is the distance to the nearest boundary, i.e.
`d = min(x, 1 − x)` for every `x`. Chapter 3 proves that this choice is forced.

---

## Chapter 2 · Format (BZT-R32)

The central idea of the fifth edition: **one unused bit of float32 is spent on a different
job.**

A 32-bit IEEE 754 number has three fields: one sign bit, an eight-bit exponent, and a
twenty-three-bit mantissa. For positive numbers the sign bit is always zero. For a program
working in `[0, 1)` that bit carries no information at all.

```
 bit 31     30 .. 23        22 .. 0
[ side ][ exponent  k ][ mantissa  y ]
```

If `s = 0` the number is in the lower half (`x = d`); if `s = 1` it is in the upper half
(`x = 1 − d`). The remaining bits are unchanged: they now store `d` instead of `x`.

```python
def encode(x):                       # x in [0, 1)
    side = 0 if x <= 0.5 else 1
    dist = x if side == 0 else 1.0 - x
    return (side << 31) | (f32_bits(dist) & 0x7FFFFFFF)

def decode(code):
    dist = bits_f32(code & 0x7FFFFFFF)
    return dist if not (code & 0x80000000) else 1.0 - dist
```

These two functions are the whole format. There is no new arithmetic: ordinary float32
rounding is applied, only now to the remainder.

| `x` | side `s` | remainder `d` | code (hex) | decoded |
|---|---|---|---|---|
| 0.125 | 0 | 0.125 | `0x3E000000` | 0.125 |
| 0.75 | 1 | 0.250 | `0xBE800000` | 0.75 |
| 0.9999999 | 1 | 1.000·10⁻⁷ | `0xB3D6BF95` | 0.9999999 |

*Table 2.1 — full encoding path for three numbers.*

### Properties

- In the lower half (`x ≤ 0.5`) BZT-R32 behaves exactly like float32: `s = 0`, `d = x`. The
  new format is therefore an extension, not a violation, of the old one.
- In the upper half (`x > 0.5`) it stores the remainder and keeps the relative error, measured
  against the remainder, below `2⁻²⁴`.
- The number of codes is `2³¹`: the sign bit is now meaningful, so the format loses no state.
- The boundary values `0` and `1` need a separate convention: `[0, 1)` is half-open, and
  `1.0` is represented by the core. For `x = 1.0` we have `f = 0`, `d = 1`, which is outside
  the `0.5` bound of Definition 1.1, so `1.0` is handled as a special case: core `n = 1`,
  remainder `d = 0`.

---

## Chapter 3 · Where the boundary must be

In earlier editions the ring was opened on one side only: accuracy improved as the number
approached 1 and did not improve as it moved away from 0. The natural question is: from which
point should the ring start — 0.9, 0.99, 0.999?

### Two regimes

A one-sided notation has two regimes. The **body** regime: `f` itself is stored with a fixed
step, i.e. with absolute error `ε_a`. The **ring** regime: `d` is stored with relative
accuracy `ε_r`. The error measured against `d` then looks like

```
body:   ε_a / d          ring:   ε_r
```

The first expression grows without bound as `d` shrinks; the second does not change. The ring
regime should therefore be used as widely as possible — the threshold should move *down*,
towards zero. The second edition interpreted this backwards.

*Table 3.1 — largest relative error (against the remainder), six-digit decimal model, 2000
points per interval.*

| `d` interval | threshold 0.9 | threshold 0.99 | threshold 0.999 | two-sided |
|---|---|---|---|---|
| 0.1 … 0.5 | 5.00·10⁻⁶ | 5.00·10⁻⁶ | 5.00·10⁻⁶ | 5.96·10⁻⁸ |
| 0.01 … 0.1 | 4.99·10⁻⁵ | 4.99·10⁻⁵ | 4.99·10⁻⁵ | 5.96·10⁻⁸ |
| 0.001 … 0.01 | 4.99·10⁻⁴ | 5.00·10⁻⁴ | 5.00·10⁻⁴ | 5.96·10⁻⁸ |
| 1e-06 … 0.001 | 0.50 | 0.50 | 0.50 | 5.96·10⁻⁸ |

The first three columns are nearly identical: in the smallest interval the remainder never
falls into the ring regime, wherever the threshold is placed. In a one-sided notation the
choice of threshold does not solve the problem — it only changes which interval hurts. Only
the last column, the two-sided notation, gives the same small error in every interval.

### The true crossing point

For float32 in `[0.5, 1)`, `ulp = 2⁻²⁴`, hence half an ulp is `2⁻²⁵`. The relative error of the
ring notation is `2⁻²⁴`. Equating them:

```
2⁻²⁴ = 2⁻²⁵ / d    ⟹    d = 0.5.
```

**Theorem 3.1 (optimal threshold).** With respect to the error measured against the
remainder, the ring notation is better than the body regime if and only if `d < 0.5`.
Therefore the optimal threshold is `0.5`, i.e. the distance to the nearest boundary. The
values 0.9, 0.99 and 0.999 are not thresholds, but arbitrarily chosen points.

*Proof.* If `d < 0.5` then by definition `d = 1 − f`, i.e. `x` is near 1 and float32 stores
its remainder with relative error larger than `2⁻²⁵/d`, while the ring notation gives
`2⁻²⁴`. Solving the inequality yields `d < 0.5`. If `d > 0.5` then `x` is near zero, and
float32's relative error is `2⁻²⁴` — the same as the ring, so there is no extra gain. Hence
the crossing point is exactly `0.5`. ∎

Practical consequence: the threshold does not have to be chosen. In the two-sided notation
`d` never exceeds `0.5`, so the whole interval is "ring" and the body regime disappears
entirely. That is exactly what the single bit of chapter 2 accomplishes.

### Why is it free?

The two-sided notation requires no additional bit, and the reason is stated precisely in the
theorem of chapter 5: in `[0, 1)` the sign bit is never used, i.e. it is an idle resource. It
was given a new meaning; no new bit was added.

---

## Part II · Proofs

### Theorem I1 · Uniqueness

For every `x ∈ [0, 1)` the pair `(s, d)` of Definition 1.1 is unique.

*Proof.* Two cases. If `x ≤ 0.5`, then `s = 0`, `d = x` is a solution; for `s = 1` we would
need `d = 1 − x ≥ 0.5`, which satisfies `d ≤ 0.5` only at `x = 0.5`, where both branches give
the same code. If `x > 0.5`, then with `s = 0` we would have `d = x > 0.5`, so `s = 1`,
`d = 1 − x < 0.5` is the only solution. ∎

*Remark.* The point `x = 0.5` is where the two branches meet. In encoding `s = 0` is chosen;
in decoding this makes no difference.

### Theorem I2 · Bound on the remainder error

In BZT-R32, for every `d ∈ (0, 0.5]`,

```
|d̂ − d| ≤ 2⁻²⁴ · d        for d ≥ 2⁻¹²⁶      (normal range)
|d̂ − d| ≤ 2⁻¹⁵⁰            for d <  2⁻¹²⁶      (subnormal range)
```

*Proof.* The binary32 mantissa has `p = 24` bits. Rounding to the nearest number does not
exceed half an ulp. For `d ∈ [2ᵉ, 2ᵉ⁺¹)` with `e ≥ −126` we have `ulp = 2ᵉ⁻²³ ≤ 2⁻²³·d`,
hence half an ulp `≤ 2⁻²⁴·d`, independent of `e`. The exponent field is 8 bits wide, so
`e ≥ −126` is exactly the normal range; below it the encoding is subnormal, the spacing is
fixed at `2⁻¹⁴⁹` and half an ulp is `2⁻¹⁵⁰`, which no longer scales with `d`. Hence the
absolute bound `2⁻¹⁵⁰` in the subnormal range, with relative error `2⁻¹⁵⁰/d` rising to `1`
at `d = 2⁻¹⁵⁰`, where `d̂ = 0`. ∎

> **Correction (audit, 2027-01-01).** This theorem was previously stated for every
> `d ∈ (0, 0.5]`, with the proof concluding "the bound does not depend on `e`, i.e. it holds
> however small `d` is". That conclusion is wrong. It holds however small `d` is *within the
> normal range*; the subnormal range breaks it, and the proof's own step `ulp = 2⁻²³` is the
> step that silently assumes `e ≥ −126`.
>
> Measured in exact rational arithmetic (`Fraction`; the conversion to binary32 is the only
> rounding, and it is the step being tested):
>
> | `d` | `\|d̂ − d\|` | claim `2⁻²⁴·d` | violated by |
> |---|---|---|---|
> | `2⁻¹²⁶ + 2⁻¹⁵⁰` | `2⁻¹⁵⁰` | `2⁻¹⁵⁰·4` | holds |
> | `2⁻¹²⁷ + 2⁻¹⁵⁰` | `2⁻¹⁵⁰` | `2⁻¹⁵¹` | **2×** |
> | `2⁻¹³⁰ + 2⁻¹⁵⁰` | `2⁻¹⁵⁰` | `4.379e-47` | **16×** |
> | `2⁻¹⁵⁰` | `2⁻¹⁵⁰` (`d̂ = 0`) | `4.176e-53` | **1.678e7× = 2²⁴** |
>
> The threshold is exactly `2⁻¹²⁶`: the statement holds at `d = 2⁻¹²⁶` and fails at
> `d = 2⁻¹²⁷`. Every `<` above is a strict rational comparison, not a float comparison.
>
> The same defect, in a different format, was found and fixed independently in
> `BZT-CE32-bit21-bit24` as finding F-A22 — there the grid's finest binade begins above the
> theoretical floor because one code is reserved for the exact offset, and the bound was
> likewise quoted for all `d`. A bound quoted without the hypothesis that makes it true is
> not a bound. This repository now states the hypothesis in the theorem, not in a footnote.

### Theorem I3 · The remainder law of float32

For `x = 1 − d ∈ [0.5, 1)`, `|x̂ − x| ≤ 2⁻²⁵`; hence the error measured against the remainder
does not exceed `2⁻²⁵/d` and diverges as `d → 0`.

*Proof.* In `[0.5, 1)` the ulp is `2⁻²⁴`, half an ulp is `2⁻²⁵`. The rounding error does not
exceed that bound. Dividing it by `d` gives `2⁻²⁵/d`, which grows as `d` decreases. ∎

*Consequence:* at `d = 10⁻⁷` the theoretical bound is 0.298, i.e. 30 %. In the measurement of
chapter 6 the largest error is 0.200 — inside the bound.

### Theorem I4 · Optimal threshold

With respect to the error measured against the remainder, the ring notation is better than
the body regime only when `d < 0.5`; hence the optimal threshold is `0.5`.

*Proof.* From I2 and I3 two functions follow: `ε_ring(d) = 2⁻²⁴` and `ε_body(d) = 2⁻²⁵/d`.
Solving `2⁻²⁴ < 2⁻²⁵/d` gives `d < 0.5`. For `d ≥ 0.5` the number is near zero, so the body
regime and the ring regime give the same result. The best strategy is therefore always to
choose the ring. ∎

### Theorem I5 · Free accuracy

BZT-R32 requires not a single additional bit compared with float32.

*Proof.* In `[0, 1)` the sign bit of float32 is always zero, i.e. it carries no information:
31 bits give `2³¹` codes. BZT-R32 also has `2³¹` codes, only distributed differently: half to
the lower half, half to the upper half. Since the number of codes is unchanged, the capacity
of the format does not decrease, while accuracy becomes uniform in the remainder. ∎

*Remark.* This is not a "free lunch": the price is stated in theorem I12 — it is paid in
absolute accuracy.

### Theorem I6 · Bit bound

Storing `M` equiprobable values losslessly requires at least `log₂M` bits on average. For
`M = 10⁹` this is 29.90 bits, so BZT-30 is nearly optimal.

*Proof.* This is a consequence of Shannon's coding theorem (1948): the entropy is
`H = log₂M`, and no one-to-one code can give an average length shorter than `H`. Computation:
`log₂10⁹ = 29.897`. The redundancy of BZT-30 is `30 − 29.897 = 0.103` bits, i.e. 0.34 %. ∎

*Consequence:* the first edition's claim "27 bits to 13 bits" is mathematically impossible.
13 bits distinguish only 8192 different values.

### Theorem I7 · Merging rings is useless

Merging two adjacent rings into one loses at least 2.32 bits.

*Proof.* If the ring width increases tenfold, one decimal digit must be added to the mantissa
to keep the same relative accuracy: `log₂10 = 3.32` bits. In exchange at most one bit is saved
in the exponent field (two states instead of one). Net result: `3.32 − 1 = 2.32` bits lost. ∎

### Theorem I8 · Order key

Let `K(x) = raw(d)` if `s = 0`, and `K(x) = 0x7E000000 − raw(d)` if `s = 1`. This function is
monotonically increasing on `[0, 1)`.

*Proof.* For `s = 0`, `x = d` and `raw` increases with `d`, hence so does `K`. For `s = 1`,
`x = 1 − d`, i.e. `x` increases as `d` decreases; `raw(d)` decreases, hence
`0x7E000000 − raw(d)` increases. At the meeting point (`x = 0.5`) both branches give
`0x3F000000`, so there is no jump. ∎

*Measurement (chapter 8):* in 1 000 000 samples, 0 strict order violations. With a 32-bit key,
3110 equalities occur — numbers closer than `2⁻²⁴`.

### Theorem I9 · Accuracy bound of the key

A 64-bit key built from the pair `(s, d)` resolves the remainder down to `2⁻⁶⁴`, whereas in
binary64 `x` itself lies on a grid of step `2⁻⁵³`.

*Proof.* In `[0.5, 1)` the step of binary64 is `2⁻⁵³`, so all `d < 2⁻⁵⁴` round to the same
`x`. The key converts `d` to an integer: `q = ⌊d · 2⁶⁴⌋`, and remainders differing by more
than `2⁻⁶⁴` give different `q`. ∎

*Measurement:* sixteen remainders differing by `2⁻⁶⁴` give one value in binary64 and sixteen
values in the key.

### Theorem I10 · Geometry does not change entropy

Drawing 30 bits as a 5×6 grid gives no compression.

*Proof.* A bijective drawing is a permutation of bit positions. A permutation does not change
the amount of information: `2³⁰` input states give `2³⁰` output states. If the drawing is not
bijective, it loses data. ∎

*Remark.* The value of the grid is didactic and mnemonic, not computational.

### Theorem I11 · Exact recovery

If `x ∈ [0.5, 1)` is a binary64 number and `d = 1 − x < 2⁻²⁹`, then BZT-R32 reconstructs `x`
without error.

*Proof.* By Sterbenz's lemma, for `x ∈ [0.5, 2]` the difference `1 − x` is computed exactly,
so `d` is an exact multiple of `2⁻⁵³`: `d = m·2⁻⁵³`. If `d < 2⁻²⁹` then `m < 2²⁴`, i.e. `d`
requires at most a 24-bit mantissa and is represented exactly in binary32. Rounding changes
nothing. ∎

*Measurement (chapter 6):* in the interval `10⁻⁹ … 10⁻⁸` recovery is 100 % exact; that is why
the median in that column is zero.

### Theorem I12 · Trade-off theorem

With 32 bits, absolute and relative accuracy cannot be equalised at the same time: fixed32 and
BZT-R32 win in different metrics, and the crossing point is `d = 2⁻⁹`.

*Proof.* In `[0, 1]` the absolute half-error of fixed32 is `2⁻³³`, hence the relative error is
`2⁻³³/d`. The relative error of BZT-R32 is `2⁻²⁴`. Equating: `2⁻³³/d = 2⁻²⁴ ⟹ d = 2⁻⁹ ≈
0.00195`. Hence for `d > 0.002` fixed32 is better with respect to the remainder, and for
`d < 0.002` BZT-R32 is better. Satisfying both at once would need more than `2³²` codes. ∎

*Measurement (chapter 7):* on the "near 1" set BZT-R32 is 22× more accurate than fixed32; on
the "uniform" set fixed32 is 86× more accurate.

None of the twelve proofs required new mathematics: all follow from rounding rules,
Sterbenz's lemma and counting. This is deliberate — a checkable result looks like this.

---

## Part III · Measurements (chapter 6, excerpt)

*Table 6.1 — how accurately the remainder is stored. Largest relative error against `d`.*

| `d` interval | float32 median | float32 max | BZT-R32 median | BZT-R32 max | gain |
|---|---|---|---|---|---|
| 1e-9 … 1e-8 | 1.00 | 1 | 0 | 5.96·10⁻⁸ | ∞ |
| 1e-8 … 1e-7 | 0.87 | 1 | 2.09·10⁻⁸ | 5.95·10⁻⁸ | 41 690 150× |

The theoretical bound `2⁻²⁴ ≈ 5.96·10⁻⁸` is respected in every interval; float32's error
reaches 1 (i.e. 100 %) near the boundary.

---

## Status of these results

Theorems I1–I12 are proved within the stated domain: IEEE-754 binary32/binary64, the interval
`[0, 1)`, round-to-nearest-even, and the rounding rules quoted above. They are **not** a claim
about all arithmetic operations, all IEEE-754 values, or all physical measurements. The
measurements were made on a 4-core VPS and a small sandbox; they are not an HPC or QPU
experiment, and they are not independent peer review.

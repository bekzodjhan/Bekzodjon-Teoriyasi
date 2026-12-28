# Design decisions, each with the measurement that forced it

Every entry states the alternative that was rejected and the number that rejected it. If a
number is quoted here it comes from a file in `results/` or from a test in `tests/`.

## D-1 — The reference is exact rational arithmetic, never Python's `float`

`bzt_ce32/reference.py` converts every input to `fractions.Fraction` (from the decimal
string when the caller passes a string, from the binary64 value otherwise) and every decoder
returns a `Fraction`. Errors are exact rational differences; the binary64 conversion happens
only when a CSV row is written. Deterministic, and it cannot hide an error inside the
"reference".

Cost: ~30-40 µs per encode (results/speed.csv). Acceptable for verification, useless for
throughput — which is why the C path exists and is reported separately.

## D-2 — The canonical RING grid is `hull_flt` (gap-relative), not `fix` (uniform)

Both grids spend the same 22 ring bits; they differ in how those bits are allocated.

| gap to integer | P24 (binary32) | A21 `fix` | A21 `hull_flt` |
|---|---|---|---|
| 1e-7 | 1.0e-7 | 1.0e-7 | **1.5e-13** |
| 1e-4 | 8.2e-7 | 1.0e-7 | **1.7e-10** |
| 1e-2 | 2.1e-6 | 9.5e-9 | 9.5e-9 |
| 0.1 | 1.5e-6 | 9.5e-8 | 3.8e-7 |
| 0.49 | 2.1e-6 | 9.5e-9 | 1.7e-6 |

Max absolute error over n in [1,127], both signs (`results/near_integer_by_gap.csv`).

The hull grid wins by up to 6.8e5 where the project's goal lies (values just off an
integer), and loses by at most 1.3x against binary32 mid-cell. The uniform grid never wins
big and never loses — it is the "safe" choice.

Decision: **hull is canonical** (`a21`, `a22`, `a23`), `fix` stays available as
`a21_fix`/`a22_fix`/`a23_fix` and is the better choice for fixed-point-like workloads.
Both are specified and both are measured; the report never quotes one without the other.

## D-3 — The encoder is the *minimum*, not a two-candidate guess

Encode = argmin over {one BODY candidate, the ring candidate and its 4 ring neighbours} of
distance, tie-broken by (class rank, LSB parity, code). Without this, every BODY/RING
boundary produced non-monotone codes and the round trip was not idempotent. The exhaustive
C run over 2^32 codes (`results/exhaustive.csv`) shows 0 non-canonical codes among the
representable canonical set for all four formats.

## D-4 — Bit-sortability is given up, deliberately

A format that owns `[0,1)` and `[2^N, inf)` with one class cannot be bit-sortable
(Proposition 2, SPEC §8). The alternative — RING = `[0, 2^N)` including `[0,1)` — makes the
codes sortable and costs the small-magnitude accuracy: on a 2^-22 grid, 1e-7 becomes
2.4e-7, a 137% relative error, and every ML weight near 0.02 is quantised to 0.02 ± 1.2e-7
(~1e-5 relative — actually acceptable) but values of 1e-6 are destroyed (1e-6 → 0 or
2.4e-7, 76% error).

Decision: keep the zone, document the loss, provide `(class rank, key)` ordering and a
signed sort key that is monotone inside a class. A test
(`test_bit_sortability_is_impossible_with_the_ring_zone`) asserts the counter-example.

## D-5 — P24 is binary32 and is reported as binary32

The handoff document asks for a "Float32-compatible" direction (A). Implementing it proves
that the layout is IEEE-754 and nothing else: `tests/test_p24_bitexact.py` compares against
the hardware cast bit for bit, including ±0, ±inf, NaN and all subnormals. **No new format is
claimed.** The BZT contribution to P24 is the exact accumulator (D-6).

## D-6 — The mechanism attached to P24 is an exact accumulator, not a format

`ExactAccum` keeps the sum in 768 bits of exact signed binned integers (Kulisch-style) and
rounds once at the end. Measured on 1e6 float32 products (`csrc/bench.c`):

| method | relative error vs exact | ns per term |
|---|---|---|
| sequential float32 | 6.5e-5 | 0.89 |
| sequential float64 | 1.8e-14 | 0.88 |
| exact accumulator (C) | 0 (correctly rounded) | 30.7 |

34x slower than the hardware loop, 4 orders of magnitude more accurate, order-independent
(`tests/test_arithmetic.py::test_accumulator_is_order_independent`). This is the only place
where "better than float32" is stated without a distribution, because it is a *mechanism*
claim: the result is the correctly rounded exact sum, which no ordering of float32 adds can
reproduce.

## D-7 — A22 and A23 are reported but not recommended

They are the same machine with a different nucleus/ring split. Measured consequences:

* A23 equals binary32 in `[0,1)` (same 24-bit significand) and is 2x better in its zone
  `[1,32)`, but its max finite is 4.3e9 and its subnormal step is 1.1e-16 — it cannot hold
  money (1e12) or 1e-20.
* A22 is the middle point: max finite 1.8e19, zone to 64, 2^-23 step.
* A21 keeps binary32's full range and subnormal grid, which is what makes it a *drop-in*
  candidate.

Decision: A21 is the recommended member of the family; A22/A23 exist to measure the
trade-off, and the report says so.

## D-8 — Nothing is claimed for hardware that was only measured in software

No silicon, no SIMD, no FPGA. The speed table has a `python` block (prototype, not
comparable) and a `native` block (C, `-O2`, scalar). The README states this in the first
screen. The 63 ns encode time is a software number and is presented as "usable for
offline quantisation, not for an inner loop".

## D-9 — The ML story is "storage, not arithmetic"

Measured on `benchmarks/ml_workloads.py` (`results/ml.csv`):

| workload | P24 storage | A21 storage | A21 arithmetic | posit32 storage |
|---|---|---|---|---|
| dot(4096) | 3.6e-8 | 2.1e-8 | 4.5e-6 | **7.9e-9** |
| matmul(64) | 2.8e-5 | 1.2e-4 | 9.6e-5 | **5.8e-6** |
| softmax(64x512) | 1.3e-6 | 3.4e-6 | 3.4e-6 | **7.0e-8** |
| MLP forward | 3.9e-4 | 3.6e-3 | 3.7e-3 | **3.1e-5** |

(max relative error of the final output vs a binary64 reference, one seed,
`results/ml.csv`; `grad_accum` in the CSV behaves the same way.)

Three honest conclusions:

1. The near-integer zone does **not** help random ML tensors. Posit32 wins every row,
   because its precision follows the exponent while A21 spends two bits on a class field
   that random data never uses. A21 is at best equal to P24 (dot) and 4-9x worse elsewhere.
2. Quantising after every operation (`arithmetic`) is 2-100x worse than quantising once
   (`storage`): the format is a storage format unless a fused kernel guarantees a single
   rounding.
3. Q16.16 is unusable for ML (`results/ml.csv`: 1.2e-4 on dot, 6.3e-4 on gradient sums,
   relative error 1.0 on softmax because every probability underflows to 0).

Where the zone *does* pay in ML: batch normalisation statistics, accumulated counts,
padding masks, and anything that is an integer plus a small residual — measured at
1e-13..1e-10 in `results/near_integer_by_gap.csv`.

## D-10 — Old work is archived, not deleted

`archive/` holds the old codec files with a README stating where they came from and that
they are frozen. The repository's own suites still pass (137 tests, `docs/findings.md`).

---

## D-11 — Measure every format in one process, one compiler, one dataset

Early speed numbers compared a Python prototype (with `Decimal` and `Fraction`) against a
hardware cast, which measures the language, not the format. The rule now: `csrc/bench2.c`
runs every kernel over the same arrays, in one process, with `-O2` and no `-march=native`,
warms up, takes the median of 7 repetitions, folds every result into a checksum, and reports
accuracy next to the timing so speed cannot be quoted alone. The posit32 C implementation is
ours and was cross-validated against `bzt_ce32/posit.py` (4,013 encode and 20,004 decode
values, 0 mismatches) before being used as a baseline.

## D-12 — Spend the two class bits on "which ring grid", not on extra exponent

A21H keeps A21's geometry and only redefines class `10` as the uniform ring (payload 0 =
infinity). Cost: nothing at encode/decode time beyond one extra candidate comparison. Benefit:
the pointwise minimum of both grids, so the near-integer win and the mid-cell floor are held
at the same time (`results/near_integer_by_gap.csv`: best or equal-best in all 12 rows).
Rejected alternative: a third grid or a 3-bit class field — every extra grid bit is taken
from the significand, and the measurement showed the two existing grids already reach the
2^-23 floor that A21-fix provides.

## D-13 — Canonical codes are defined by exact error, not by rounded error

The tie between two candidates that decode to the same double must be decided *before* the
double is formed. Comparing `fabs(a - v)` in binary64 makes the choice depend on rounding
noise and produced F-07. The rule is now "smallest exact dyadic error, then class rank, then
even code, then smaller code", implemented with integer residues in C and `Fraction` in
Python, and the exhaustive verifier proves 0 non-canonical codes over 4 x 2^32.

# BZT-CE32

A 32-bit numeric format family that spends its bits on **absolute precision inside a bounded
integer range** instead of relative precision everywhere, plus the measurements that show
when that is worth it and when it is not.

Status: **research prototype, v1.0.0.** The specification is complete and every claim in it
is backed by a test or a CSV in `results/`. Nothing here is production-ready and nothing here
has been in silicon.

```
python3 -m pytest tests -q        # 252 tests
make -C csrc check                # bit-exactness vs Python + all 2^32 codes decoded
python3 benchmarks/accuracy.py    # -> results/accuracy.csv
```

## 1. What is in the family

| name | layout | what it is |
|---|---|---|
| **BZT-P24** | 1 sign + 8 exponent + 23 fraction | **exactly IEEE-754 binary32.** Implemented to prove it is binary32 and not to claim a new format. The BZT part is the exact accumulator (§4). |
| **BZT-A21** | 1 sign + 2 class + 8 scale + 21 significand (RING: 7 nucleus + 22 ring) | the recommended adaptive format: binary32's range, 2^-23 absolute precision throughout `[1,128)` |
| **BZT-A21-fix** | same, uniform ring grid | the "safe" variant: flat 2^-23 precision in the zone, killing the near-integer win |
| **BZT-A22 / A23** | 7/22 and 6/23 scale/significand splits | the same machine with a wider/greater zone; measured, not recommended |
| baselines | Q16.16, posit32 es=2 | implemented in the same package so the comparison is like-for-like |

Bit layout of A21 (bits 31…0):

```
31   30 29   28 … 22        21 … 0            class 00 (RING)
 s    c c    scale (8)      significand (21)
 s    c c    nucleus (7)    ring code (22)   class 01 (BODY)
 s    10     0 …                               class 10 = ±Infinity
 s    11     0 …                               class 11 = NaN (canonical 0x7FFFFFFF)
```

Decode (`u(r)` is the ring map, SPEC §4.1):

```
BODY:  value = (-1)^s * 2^(scale - 127) * (1 + significand / 2^21)
RING:  value = (-1)^s * (nucleus + u(ring))           u in [0,1), gap-relative
```

The ring stores the gap to the nearest integer as a small binary float, so a value `n + d`
is stored with absolute error `<= d * 2^-17` — the closer to an integer, the more precisely
it is stored. That is the whole idea, and `results/near_integer_by_gap.csv` is its proof.

## 2. Install

Pure Python 3.11+ for the package and tests; `numpy` for the vector quantiser and the ML
benchmarks; `gcc` for the native verification and speed numbers.

```
python3 -m venv .venv && . .venv/bin/activate
pip install numpy pytest           # mpmath only if you re-run the old suites
python3 -m pytest tests -q
make -C csrc                       # builds build/{exhaustive,selftest,bench}
```

There is no packaging step and no native extension: `bzt_ce32/` is imported from the
repository root (`conftest.py` puts it on `sys.path`).

## 3. Run the tests

```
python3 -m pytest tests -q                      # everything (252)
python3 -m pytest tests/test_p24_bitexact.py -q # P24 vs hardware float32, bit for bit
python3 -m pytest tests/test_boundaries.py -q   # ±0, ±inf, NaN, subnormals, zone edges
python3 -m pytest tests/test_monotonicity.py -q # ordering, and the proof that raw codes do not sort
python3 -m pytest tests/test_prior_art_bugs.py -q  # reproduces the defects in the old code
python3 -m pytest tests/test_arithmetic.py -q   # correctly rounded ops + exact accumulator
make -C csrc check                              # C vs Python on 16040 vectors, then 4*2^32 codes
```

`tests/` is organised by claim, not by module: `test_p24_bitexact`, `test_boundaries`,
`test_error_bounds`, `test_monotonicity`, `test_roundtrip`, `test_special_values`,
`test_arithmetic`, `test_posit_vectors`, `test_fixedpoint`, `test_vector_agreement`,
`test_prior_art_bugs`.

## 4. Run the benchmarks

```
python3 benchmarks/accuracy.py            # exact reference, 2000 values per dataset (~5 s)
python3 benchmarks/accuracy.py --quick    # 400 per dataset (~1 s)
python3 benchmarks/speed.py               # Python prototype timings + native if built
make -C csrc bench                        # writes results/speed_native.csv
python3 benchmarks/exhaustive.py          # all 2^32 codes x 4 formats (~90 s, 4 cores)
python3 benchmarks/ml_workloads.py        # dot/matmul/softmax/MLP/gradient (~20 s)
```

Every script writes a CSV into `results/` and prints the same numbers. `results/README.md`
is a transposition of those CSVs.

## 5. Results in one screen

Absolute error at `n + d` for `n` in `[1,127]`, both signs, exact reference
(`results/near_integer_by_gap.csv`):

| gap `d` | P24 (binary32) | A21 (ring) | A21-fix | posit32 es=2 |
|---|---|---|---|---|
| 1e-7 | 1.0e-7 | **1.5e-13** | 1.0e-7 | 1.0e-7 |
| 1e-4 | 8.2e-7 | **1.7e-10** | 1.0e-7 | 1.4e-7 |
| 1e-2 | 2.1e-6 | 9.5e-9 | 9.5e-9 | 2.3e-7 |
| 0.1 | 1.5e-6 | 3.8e-7 | **9.5e-8** | 3.8e-7 |
| 0.49 | 2.1e-6 | 1.7e-6 | **9.5e-9** | 2.3e-7 |

Uniform data in `[-1,1]` (`results/accuracy.csv`): P24 max rel `5.7e-8`, A21 `2.3e-7`
(the two class bits cost exactly two significand bits), A23 `5.7e-8`, posit32 `2.2e-8`.
Log-uniform data over 24 decades (`10^-12 .. 10^12`): P24 `5.9e-8`, A21 `2.4e-7`,
posit32 `3.6e-6`, and A23/Q16.16 overflow to infinity (`1.0`). A21 beats posit32 here by 15x
because posit32 spends regime bits on every extra exponent while A21 keeps a fixed 8-bit
scale field — the opposite of the `[-1,1]` result, which is why both tables are reported.

Speed, C `-O2`, single core (`results/speed_native.csv`): P24 encode/decode 3.6 ns (one
instruction), A21 encode 63 ns, decode 14 ns, in-format add 87 ns. The exact accumulator
costs 30.7 ns per term against 0.89 ns for a hardware float32 dot product — 34x slower,
correctly rounded, order-independent.

## 6. What this project does **not** claim

* That A21 is a better format than binary32 or posit32. It is better for one thing:
  values near integers inside `[1,128)`. Elsewhere it is equal or worse, and the tables say
  by how much.
* That it saves memory. Every code is 32 bits, same as binary32 — no compression claim.
* That it is fast. 63 ns per encode is a software number; there is no hardware.
* That the old code was wrong. It passes its own 137 tests; it is unproven in the places
  listed in `docs/findings.md`.
* That bit patterns sort. They do not, and §8 of the specification proves they cannot.

## 7. Documentation map

| file | content |
|---|---|
| `SPECIFICATION.md` | normative: bit layouts, encode/decode formulas, class rules, special values, error bounds with proofs, limitations |
| `docs/findings.md` | review of the existing BZT code, defects F-01…F-06 with reproductions, audit of the handoff document's numbers |
| `docs/design-decisions.md` | D-1…D-10: every design choice with the measurement that forced it |
| `results/README.md` | all measured tables, generated from the CSVs |
| `results/*.csv` | accuracy, accuracy per binade, near-integer by gap, ML workloads, native speed, exhaustive code-space |
| `archive/` | the old codecs, frozen, with provenance |
| `csrc/` | C core (encode/decode/accumulator), exhaustive verifier, vector self-test, benchmark |
| `tests/` | 252 tests, one file per claim |

## 8. Status

* Specification: complete for A21/A21-fix/A22/A23, P24, Q16.16, posit32 es=2.
* Tests: 252 passing; C self-test 16,040/16,040; exhaustive code space 4 × 2^32 with 0
  monotonicity violations and 0 non-canonical resolvable codes.
* Open: hardware/SIMD implementation, a fixed-point API that keeps the deepest ring binades
  (limitation L-3), and a wider posit comparison (posit16/posit8 in the same harness).

# Changelog

## 1.1.0 — 2026-12-28

Second iteration: new hybrid format, fast C path, exact-error canonicality, and a fair
speed protocol. Two defects in the reference encoder were found and fixed.

### Added
* **BZT-A21H** (`bzt_ce32.a21.HybridFormat`, `csrc/bzt_fast.h:BZT_A21H`) — class `00` = hull
  ring, `10` = uniform ring, so a single code holds `min(2^-23, d * 2^-17)` error. Best or
  equal-best in all 12 near-integer gap rows; dominates both parent grids pointwise.
* `csrc/bzt_fast.{c,h}` — integer-only fast encode/decode for the a-family, A21H and posit32
  es=2, all bit-identical to the reference and to Python.
* `acc46` — exact dot product on the 2^-23 grid (one `__int128` multiply-add per term,
  3.57 ns/term, zero error), plus `bzt_ce32/exactdot.py` and its tests.
* `csrc/bench2.c` + `benchmarks/native_bench.py` + `results/speed_fair.csv` — one process, one
  compiler, identical arrays, warm-up, median of 7 repetitions, accuracy printed next to speed.
* `csrc/selftest_fast.c` — cross-checks the fast path against the reference on 1.6e6 random
  doubles and against the Python vectors.
* `tests/test_hybrid_and_exactdot.py` — 7 new tests (259 total).
* `docs/findings.md` F-07…F-09, `docs/design-decisions.md` D-11…D-13, SPEC §8A–§8C.

### Fixed
* **F-07** — the reference encoder chose between BODY and ring using rounded double
  differences; 4,760 of 1.6e6 in-zone values got a non-canonical code (e.g. `x =
  105.00000000014143` returned `0x1A4036FE` for an exactly representable value). Now compares
  exact dyadic residues; `results/exhaustive.csv` regenerated (0 non-canonical over 4 x 2^32).
* **F-08** — underflow returned `BODY|0` (`0x20000000`) instead of the canonical zero.
* Fast posit32 encode/decode were cross-validated against `bzt_ce32/posit.py`
  (4,013 encode, 20,004 decode values, 0 mismatches) before being used as a baseline.

### Changed
* `benchmarks/accuracy.py` measures A21H too; the near-integer table now has 7 columns.
* README §5 reports the fair speed table and states plainly which columns BZT loses.

## 1.0.0 — 2026-12-28

First complete research drop: specification, implementation, verification, measurements.

### Added
* `SPECIFICATION.md` — normative description of BZT-P24, BZT-A21, BZT-A21-fix, BZT-A22,
  BZT-A23, plus the Q16.16 and posit32 es=2 baselines, with proved error bounds (§9),
  the total-decode contract (§7), the ordering impossibility proof (§8) and six measured
  limitations (§15).
* `bzt_ce32/` — exact-rational reference (`reference.py`), P24 (`p24.py`), the adaptive
  family (`a21.py`), the exact accumulator and correctly rounded operations (`arithmetic.py`),
  posit32 (`posit.py`), Q16.16 (`fixedpoint.py`), numpy quantisers (`vector.py`),
  format registry (`codecs.py`).
* `csrc/` — C implementation of P24, the adaptive family, Q16.16 and the Kulisch accumulator;
  `selftest` (bit-exact against Python on 16,040 vectors), `exhaustive` (all 2^32 codes per
  format), `bench` (native timings, dot-product comparison).
* `tests/` — 252 tests: bit-exactness, boundaries, monotonicity, round trip, error bounds,
  arithmetic and special values, posit vectors, fixed point, vector/scalar agreement and
  reproductions of the prior-art defects.
* `benchmarks/` — accuracy (exact reference), speed (Python and native), exhaustive code
  space, ML workloads.
* `results/` — CSVs and a generated summary of every measurement.
* `docs/` — findings review and design decisions.
* `archive/` — the old codec files, frozen.

### Decided (with the measurement that decided it)
* The gap-relative ring grid (`hull_flt`) is canonical; the uniform grid stays as `a21_fix`.
* Bit-sortability is given up; ordering is `(class rank, signed key)` inside a class.
* P24 is reported as binary32; the BZT mechanism attached to it is the exact accumulator.
* A21 is the recommended member of the family; A22/A23 exist to measure the trade-off.

### Fixed (against the prior art)
* Independent posit32 encoder/decoder that does not inherit the sign bug of
  `bench/formats.py::posit_encode` (F-01).
* A ring implementation that does not recompute `1 - f` in floating point, so the class of
  defect that makes the old bound unreachable (F-04) cannot occur — and where a similar
  limitation is inherent (§15, L-3) it is counted and reported instead of hidden.

### Not done
* No hardware, no SIMD, no compression claim, no KYC-style "production ready" claim.

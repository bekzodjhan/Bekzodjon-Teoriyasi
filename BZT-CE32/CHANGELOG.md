# Changelog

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

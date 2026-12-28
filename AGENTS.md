## BZT-CE32 fast path (1.1.0)

- `BZT-CE32/csrc/bzt_fast.c` must stay bit-identical to `BZT-CE32/csrc/bzt.c` and to Python;
  gate with `csrc/selftest_fast.c` (16,040 vectors + 1.6e6 random doubles, 0 mismatches).
- Canonical code = smallest **exact** dyadic error, ties by class rank, even code, code.
- `BZT_A21H` (class 00 hull ring / 01 BODY / 10 uniform ring / 11 NaN) must never be worse
  than a21 or a21_fix; `acc46` is exact only on the 2^-23 grid (never feed it hull codes).
- Speed: `python3 BZT-CE32/benchmarks/native_bench.py` -> `results/speed_fair.csv`; quote a
  format together with its accuracy column. float32 wins speed; BZT wins near-integer
  accuracy and exact accumulation (3.57 ns/term, 0 error).

# Repository notes for AI agents

## Layout

* `BZT-CE32/` — the research package (spec, implementation, tests, benchmarks, results, docs).
  Everything below refers to that directory.
* `v2-yadro-halqa/`, `codecs/`, `bztx/`, `bench/`, `impl/` — the prior BZT work. **Do not
  edit or delete it.** It is the baseline; `BZT-CE32/archive/` holds the copies the tests
  load, and `BZT-CE32/docs/findings.md` documents its defects.

## Commands (run from `BZT-CE32/`)

```bash
python3 -m pytest tests -q                 # 252 tests, ~25 s
make -C csrc                               # C core: build/{exhaustive,selftest,bench}
make -C csrc check                         # 16040 vectors vs Python + all 2^32 codes
python3 benchmarks/accuracy.py             # -> results/accuracy.csv (+ bins, per-gap)
python3 benchmarks/speed.py                # -> results/speed.csv
make -C csrc bench                         # -> results/speed_native.csv
python3 benchmarks/exhaustive.py           # -> results/exhaustive.csv (~90 s, 4 cores)
python3 benchmarks/ml_workloads.py         # -> results/ml.csv
```

## Invariants (break these and the claims in the docs become false)

* `bzt_ce32/` is **normative**; `csrc/` must reproduce it bit for bit
  (`csrc/gen_vectors.py | csrc/build/selftest` must print `mismatches=0`).
* Reference arithmetic is `Fraction`. Never use Python `float` as the truth for an error.
* `a21`, `a22`, `a23` are the **gap-relative** (`hull_flt`) grids; `a21_fix`/`a22_fix`/
  `a23_fix` are the uniform ones. Do not "simplify" them into one grid: both are measured
  and the trade-off is the result (`results/near_integer_by_gap.csv`).
* The encoder is a *minimum* over BODY + ring candidates with the tie-break
  (class rank, LSB parity, code). A simpler two-candidate encoder produces non-canonical
  codes and non-monotone bit patterns; `results/exhaustive.csv` must stay at
  `noncanonical=0`.
* Raw bit patterns are **not** sortable (SPEC §8, Proposition 2). Do not add a test that
  claims otherwise; `test_bit_sortability_is_impossible_with_the_ring_zone` asserts the
  counter-example on purpose.
* P24 is IEEE binary32. Never report it as a new or more accurate format; the BZT
  contribution attached to it is the exact (Kulisch) accumulator.
* Numbers in `SPECIFICATION.md`, `README.md`, `docs/` must come from `results/*.csv`.
  If you change a benchmark, regenerate `results/README.md` from the CSVs.
* `make -C csrc` output lives in `csrc/build/` (git-ignored). `results/` is committed.

## Known limitations that must not be "fixed" by hiding them

L-3 (deep hull binades are below binary64 resolution) is counted as
`below_double_resolution` in `results/exhaustive.csv`. If you make the C path use a wider
intermediate type, update the count *and* the spec — do not silently drop the skip.

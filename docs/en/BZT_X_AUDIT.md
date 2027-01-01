# BZT-X — Repository audit

Run: `python3 -m bztx.audit` → `bztx/results/audit.json` (2026-12-23).

## 1. Inventory

| Kind | Files | Lines |
|---|---|---|
| Python | 78 | 12 208 |
| Markdown | 82 | 10 359 |
| C++ | 3 | 868 |
| Shell | 6 | 368 |
| C | 1 | 50 |
| **Total** | **170** | **23 853** |

Tests: 9 files, 92 functions. Key codec hashes are recorded in `audit.json` so any later change
to a codec that the report depends on is detectable.

Largest files are the theory editions (Markdown) and `v2-yadro-halqa/bzt3/*` (the BZT-R
implementation audited below).

## 2. Component table

| Component | Mathematical basis | Code | Test status | Defect | Proposal |
|---|---|---|---|---|---|
| BZT-L `codecs/bztl.py` | `1−x` as a 53-bit integer, domain `[0.5,1)` | present | M10 PASS (20 005 values bit-exact) | single binade, no NaN/Inf contract | keep; document the domain |
| BZT-30 `codecs/bzt30.py` | 30-bit pack of `[1e10, 11e9)` | present | M9 PASS (exact, rejects outside) | one decade only | keep |
| BZT-R `v2-yadro-halqa/bzt3/ring.py` | nucleus `n` + ring `k`, step `10^-(k+1)` | present | M1/M2/M3/M8 PASS, **M6 FAIL**, M4/M5/M7 CONDITIONAL | NaN/Inf crash; ring bound unreachable at `\|n\|≥100`; 49-bit claim assumes `\|n\|<2^24` | typed errors; `decode_pair`; document the condition |
| BZT-R32 `bench/formats.py` | 1 hull bit + binary32 of `d` | present | M11/M12 PASS | key not monotone | use `bzt32_encode_ordered` (M13) |
| BZT-Float `bztx/bzt_float.py` | Gorilla XOR (lossless) / block range + hull (lossy) | present | 12 tests; fuzz 0/6000 accepted | fixed rate (~2×) in lossy mode | two-layer mode |
| takum `bztx/formats.py` | Hunhold arXiv:2408.10594 Def. 1–2 | present | roundtrip 2^-23 (32b) / 2^-48 (64b), monotone | no arithmetic, no hardware path | keep as reference |
| posit `bench/formats.py` | Posit Standard 2022, es=2 | present | earlier 15 tests | tapered only | keep |
| **BZT-2L** `bztx/twolayer.py` | tapered hull base + sparse residual, bit-plane shuffle | present | 4 tests, CRC32 | no native kernel (~50× slower than ZFP) | C/C++ kernel |
| **BZT-RealData** `bztx/realdat.py` | NASA OMNI2 hourly, official word numbers | present | 4 channels, 1 440 h | only 60 days committed | full year + SPICE/SatNOGS |
| **BZT-2L native** `bztx/native/bzt2l.c` | same stream, byte packing, OpenMP | present | 4 tests, byte-identical at 1/2/4 threads | no SIMD, no GPU | SIMD |
| HPC / GPU / quantum | conceptual in the v2 book | partial/absent | not run | no CUDA, no MPI, no device | blocked with a plan |

## 3. Severity registry

### Critical — fixed in this version
| # | Issue | Detected by | Fix |
|---|---|---|---|
| C1 | BZT-FL / BZT-FY accepted corrupted streams (no integrity check): 1 280 of 1 528 single-byte mutations decoded silently | `bztx/security.py` | CRC32 over the payload, verified before decoding; 0 of 3 000 accepted after the fix |

### High — fixed
| # | Issue | Evidence | Fix |
|---|---|---|---|
| H1 | `bzt32_encode` not monotone as an unsigned key | `0.6 → 0xBECCCCCD`, `0.9 → 0xBDCCCCCD` | `bzt32_encode_ordered` / `decode_ordered`, same accuracy |
| H2 | Lossless decoder could read past a truncated payload | 600 truncated prefixes | length check + checksum; all rejected |

### High — open (documented, not fixed)
| # | Issue | Evidence | Proposed fix |
|---|---|---|---|
| H3 | `ring.encode` raises on NaN/±Inf (`ValueError`, `OverflowError`) | M6 | typed `CodecError` or a NaR code; add to `bzt3` with tests |
| H4 | Ring precision claim unreachable for `\|n\| ≥ 100`: `decode` returns a binary64 | M4: claimed 5e-16, `ulp(101)=1.4e-14` | `decode_pair() -> (n, d)`, or route through BZT-R32 |

### Medium
| # | Issue | Evidence | Proposed fix |
|---|---|---|---|
| M1 | Input contract unstated: `101 - 1e-15 == 101.0` in binary64 | M5 | `from_pair(n, d)`; state the contract in the README |
| M2 | "A BZT-R code is 49 bits" ignores the nucleus width | M7 | state `\|n\| < 2^24` |
| M3 | BZT-FY is fixed-rate; no tolerance knob | §6 | add a target-error mode (block size is the only knob today) |
| M4 | Adaptive rules lose 47 % on integer-like blocks | `adaptive.json`, `steps` gap 0.526 | add a distinct-ratio / integer test to the rule table |
| M5 | BZT-2L loses to ZFP at 1e-5 on Bz and on flow pressure | §6.4 | tune the residual threshold per block instead of per file |
| M6 | BZT-2L encode is 5–20× slower than ZFP end-to-end | §6.5 | the wrapper (LZMA) dominates; use zstd or a fast entropy stage |
| M7 | FP contraction broke bit-exactness between C and Python | last-bit mismatch, found by the byte comparison | build with `-ffp-contract=off -fno-fast-math` (now enforced) |
| M8 | Threaded unpacking raced on `code[i]` | decoded error 600× at 2 threads, caught by the bench | parallelise over value chunks, not planes |
| M9 | v1.2 quoted encode speed as "5–20× slower than ZFP" | true only for the LZMA mode | two modes measured: zstd-3 is 8–13 % behind, and ahead on counter-like |
| M10 | "ISS" data was actually asteroid 25544 (2×10⁸ km arc) | orbit radius check before use | LEO/GEO rows rebuilt from SatNOGS TLE + SGP4 |
| M11 | ratio quoted at equal *allowed* error flatters BZT | ZFP's achieved error is below its tolerance | both the allowed-error and achieved-error numbers are published |
| M12 | block min/max decoded to half the block range (`frexp(0)`) | bit accounting at 10⁻⁷ | extremes coded at the top of the taper, property test added |
| M13 | mantissa carry moved to the smaller octave (0.4995 → 0.125) | property test over 240 cases | carry steps down in Python and C |
| M14 | two benchmark paths disagreed on P_dyn (8.89× vs 10.32×) | cross-check of block_search against realdat | both now call `encode_best`, lzma-6 |
| M15 | the v1.5 "crossover" was an artefact: search stopped at 18 bits, format at 25 | asked why a wide base was never tried | search bisects to 40 bits; envelope has no crossover |
| M16 | a synthetic slew profile made the codec look 250× better | it compressed a piecewise-constant signal, nothing about missions | deleted, not published; no attitude claim without real telemetry |
| M17 | 6-bit exponent field proposed as the way past the 2⁻³² floor | measured on ISS.X at four tolerances | +1 bit per value, identical size: rejected |
| M18 | "the exponent is nearly constant, so run-length it" | split the base into side/exponent/mantissa and compressed each | assumption false: exponent is the largest part; split is 0.8-39 % worse |
| M19 | Voyager 10-year ratio (66.4×) could be read as typical | the series is a daily-sampled near-linear ramp | labelled easy case in the text, not a headline |
| M20 | all published ratios use LZMA-6, never justified | five backends on the same streams | brotli-11 is 4 % better, zlib-9 3-20x faster; LZMA-6 numbers stand as conservative |
| M20a | the backend was applied to BZT only; ZFP was compared unwrapped | ZFP re-measured with LZMA-6, zlib-9, brotli-11 on its own output | the 1 % lead is 2.65x against raw ZFP and **1.54x** symmetric; every ratio now carries its protocol and is rendered from JSON |
| M21 | per-channel files may not be the right container | concatenated six channels, gave ZFP the same 6×N advantage | one container per object: +18-64 %, lead 1.37-2.39x symmetric, both codecs |
| M22 | real attitude could be claimed from a downloaded CK | spiceypy needs SCLK_DATA_TYPE_85, absent from NAIF's LRO area; record length varies 5/7/8 | no slew claim; the blocker is recorded with the evidence |
| M23 | the container was only a recommendation in 6.15 | implemented it (bztx/container.py) and re-measured through the shipped path | 0.1-6 % below the experiment because the header is inside the compressed stream; still a large win |
| M24 | the attitude item could stay open forever | closed after three routes and three sessions | no further work planned; nothing is claimed or estimated about slews |

### Low
| # | Issue | Evidence | Proposed fix |
|---|---|---|---|
| L1 | `bzt_fl_lossless` ratio below 1 on random data (0.94×) | §6 | expected; document it |
| L2 | PQ baseline undertrained (6 iterations) | recall 0.21 | increase iterations or drop the baseline |

## 4. What was deliberately not changed

The v2 editions (`v2-yadro-halqa/`, `bzt2/`, `bzt3/`) and the original `codecs/` are **not
modified**. The new work lives in `bztx/` and references the old code by import. This keeps every
published edition reproducible exactly as it was, which is what the master prompt asks for
("eski versiyalarni saqlab, yangi versiyalarni alohida modulda ishlab chiq").

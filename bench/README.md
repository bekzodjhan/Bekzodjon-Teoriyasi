# bench/ — BZT-R32 vs binary32 / binary64 / posit

One question, measured: **when a number lives near 1 — a confidence, a probability, a cosine, a
remaining margin — how much of it survives storage in 32 bits?**

* Full report: [`docs/en/BZT_R32_BENCHMARK.pdf`](../docs/en/BZT_R32_BENCHMARK.pdf) (English, with a
  two-page Uzbek summary at the end) · Markdown source:
  [`docs/en/BZT_R32_BENCHMARK.md`](../docs/en/BZT_R32_BENCHMARK.md)
* Licence: MIT (see [`LICENSE`](LICENSE))
* Everything is deterministic — no RNG anywhere (`test_no_randomness_in_benchmark_source`).

## Run

```bash
pip install numpy matplotlib reportlab pytest pillow
python3 -m bench.run          # ~30 s -> bench/results/results.json + results.csv
python3 -m bench.charts       # -> bench/results/figures/*.png
python3 -m pytest bench/test_formats.py -q
```

`python3 -m bench.run --quick` is the CI variant (small sizes, writes `results_quick.json`).

## Formats

| Format | Bytes | Implementation |
|---|---|---|
| float64 | 8 | IEEE binary64 (reference) |
| float32 | 4 | IEEE binary32 |
| **BZT-R32** | 4 | 1 hull-side bit + binary32 exponent/mantissa of `d = min(x, 1−x)`; domain `[0,1]` |
| posit32 | 4 | Posit Standard 2022, `es = 2`, exact integer encode, RNE |
| posit16 | 2 | same, 16 bit |

## Headline measurements

| Measurement | binary32 | **BZT-R32** | posit32 | binary64 |
|---|---|---|---|---|
| rel. error of `1−p` at `1−p = 1.1e-7` | 5.9e-2 | **3.7e-9** | 6.9e-3 | 2.0e-10 |
| rel. error of `1−p` at `1−p = 2.1e-9` | 1.0 | **7.2e-8** | 0.81 | 1.8e-8 |
| cross-entropy, 1e6 samples, `p→1` | 1.3e-2 | **1.3e-11** | 4.1e-5 (1e5) | 0 |
| stored margin, `margin = 1e-6` | 1.3e-2 | **2.6e-9** | 1.6e-3 | 0 |
| `1−cos θ`, worst case | 1.0 | **5.9e-8** | 0.38 | 0 |
| telemetry `pos_x`, max abs err (km) | 1.1e-4 | 5.7e-5 | **7.1e-6** | 4.5e-13 |
| softmax, max rel err | 5.9e-8 | 5.9e-8 | **7.4e-9** | 0 |
| accumulation drift, 1e7 steps | 5.2e-2 | 5.2e-2 (identical) | — | 5.9e-12 |
| throughput (Python reference) | 9.2e8/s | 1.2e8/s | 1.2e5/s | 4.6e8/s |

## Honest summary

* **Wins** when the quantity of interest is a *distance to a boundary* (probability residual,
  cosine residual, remaining margin) — there it delivers binary64-level residual information in
  four bytes, and binary32 loses the value completely below `2e-9`.
* **Ties** binary32 everywhere else — below 0.5 it is bit-identical to binary32, and a test proves
  it. It does not reduce accumulation drift.
* **Loses** to posit32 on ordinary probabilities and on block-normalised telemetry, where posit's
  tapered precision has more mantissa bits near 1.
* **Not measured here:** GPU/HPC kernels, reversible (quantum) circuit cost. See §11 of the report.

## Files

```
bench/formats.py       codecs (self-contained encode/decode)
bench/tasks.py         tasks A (AI), B (telemetry), C (guidance)
bench/run.py           runner -> results/results.json, results.csv
bench/charts.py        figures
bench/test_formats.py  15 tests
bench/results/         measured data (JSON + CSV + figures)
tools/md2pdf.py        Markdown -> PDF used for the report
```

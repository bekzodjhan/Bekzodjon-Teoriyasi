# Bekzodjon Theory

> ⚖️ [Research law](docs/QONUN.md) · [Archive of lessons](docs/arxiv-saboqlar/ARXIV.md) · MIT

> 📌 **Current status, proofs and strategy (2026-12-27):** [English](docs/STATUS_EN.md) · [PDF](docs/STATUS_EN.pdf) · [O'zbekcha](docs/HOLAT_UZ.md) · [PDF](docs/HOLAT_UZ.pdf)


[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**A theory of packing multi-digit numbers into a single cell — and its working implementation.**

**Languages:** [O'zbekcha](README.md) · **English** · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [العربية](README.ar.md) · [Türkçe](README.tr.md) · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

> **For reviewers:** [one-page summary (PDF)](docs/en/SUMMARY_FOR_PROFESSORS.pdf) ·
> [mathematical core, 12 theorems in English](docs/en/MATH_CORE_en.md) ·
> [where to send and ready-to-use emails](docs/en/OUTREACH.md)

## 📚 Index of works — one repository

Each direction lives in its own folder, with its own README and its own measurements.
Numbers appear only where something was measured.

| Direction | What it is | State |
|---|---|---|
| [**BZT-2L** — spacecraft telemetry codec](bztx/README.md) | two-layer taper codec: 1.09–1.54× over ZFP with the same entropy backend (median, 30/30 channels at 1 %), object container 1.37–2.39×, ten years of OMNI2 | **v2.0, complete** |
| [**BZT-R32** — 32-bit format benchmark](bench/README.md) | the same question against binary32 / binary64 / posit, same tasks | measured |
| [**BZT-30 / BZT-L / BZT-QHCP**](codecs/README.md) | three small, dependency-light codecs | working |
| [**BZT-30 HPC**](hpc/README.md) | audited, race-free, byte-exact implementation | working |
| [**BZT-R** — core and ring](v2-yadro-halqa/README.md) | second edition: number = core + ring | theory |
| [**6th edition — "Single volume"**](v6-kitob/README.md) | full compilation of editions 1–5 | book |
| [**BZT-GNS**](gns/README.md) | geometric network number system, prototype | experimental |
| [**impl**](impl/README.md) | pure-Python codec (Termux/Android) | working |
| [**Experiment protocol**](experiments/README.md) | every result measured, reproducible, reported | rule |
| [**Theory documents**](docs/) | concept → goal → mathematical basis → new numbers | documents |
| [**For reviewers**](docs/en/SUMMARY_FOR_PROFESSORS.pdf) | one-page summary, mathematical core (12 theorems) | PDF |

> ### 🔬 BZT-2L — a codec for real spacecraft telemetry (2026-12)
>
> In this same repository — its own README, its own results, its own PDF:
>
> - 📗 [English README](bztx/README.md) · 📘 [O'zbekcha README](bztx/README.uz.md)
> - 📄 [Full report, 30 pages (PDF)](docs/en/BZT_X_FULL.pdf) ·
>   [audit — including every rejected idea](docs/en/BZT_X_AUDIT.md)
>
> **v2.0 (final):** 30 real spacecraft channels, **ten years of OMNI2** (~87 000 samples
> per channel), one-year and ten-year Horizons series. At 1 % error **1.54×** over ZFP when
> both codecs get the same entropy backend (**1.54×** median, 30/30 channels — the protocol is stated
> in every table now);
> **the object container is shipped** (`bztx/container.py`, with a CLI) for **1.37–2.39×**;
> **0.69×** of `float32`'s bytes. Six ideas that lost are documented with their numbers.
> The real-slew item is **closed** (no public reader) — no claim and no estimate.

> ### 🆕 Format benchmark — BZT-R32 vs float32 / float64 / posit (2026-12)
>
> One question, measured: **when a number approaches 1, what survives in 32 bits?**
> Four formats, three tasks (AI probability residual, telemetry, guidance residual), all
> deterministic, every number reproducible in 30 seconds.
>
> - 📄 [Report, English with an Uzbek summary (PDF)](docs/en/BZT_R32_BENCHMARK.pdf)
> - 🧪 [Code and tests (`bench/`)](bench/README.md) · [all numbers (JSON)](bench/results/results.json)
>
> Headline: at `1−p = 1.1e-7` the float32 error is `5.9e-2`, BZT-R32 `3.7e-9` (1.6e7x);
> accumulated cross-entropy over 1e6 samples: float32 `1.3e-2`, BZT-R32 `1.3e-11`.
> Where it loses is printed too: posit32 is more accurate on ordinary softmax and on
> telemetry, and on long accumulation BZT-R32 is bit-identical to float32.

---

## A letter to the reader

My name is **Bekzodjon Xudoyberdiyev**. I am an independent researcher from
Uzbekistan, working outside a university. Everything in this repository is my own
work: the theory, the code, the measurements and the books.

I am looking for professors and research groups who are willing to read this
material critically, reproduce the measurements on their own hardware, and tell me
where I am wrong. I would rather be corrected than believed.

The complete book (181 pages, 6th edition) is in Uzbek. This page is a summary of
the same content in English, with the numbers taken directly from the code and the
measurement logs in this repository.

---

## 1. The problem

Large systems store numbers as text. A 13-digit order ID, a timestamp, a price or a
transaction identifier takes **13.89 bytes** as JSON (digits plus a comma; the band is
`0 … 10¹³−1`). At 10¹² records that is **13.89 TB** of payload, of which most bytes carry
no information. A 14th digit costs another 1.00 B per record and changes nothing else —
see the measured band table in §4.

The usual answers are generic compressors (gzip 6.72 B, xz 6.25 B) or variable-length
encodings (varint 6.56 B, Elias delta 6.53 B, Golomb-Rice 5.62 B). All of them treat
the number as a string of bytes and ignore what the number *is*.

## 2. The idea

I do not store the digits. I store the **position** of the number.

A number is written as a **core + ring**: a core index, and a ring that encodes how
close the number is to the next boundary (`0.99 → 0.999 → 0.9999`). When the ring
closes, a new core begins. This gives a single cell — one token, one index — that
addresses a whole window of numbers:

```
100 000 000 000 .. 1 999 999 999 999  =  1.9·10¹² values  →  41 bits
```

One 64-bit cell therefore addresses **9.7 million such windows**. On top of that
core idea there are three layers:

| Layer | What it is | Where |
|---|---|---|
| **B-codec** | lossless bit-packing of arbitrary integers | `impl/bcodec.py` |
| **B-number / B-cell / B-token** | the notation: one number = one cell = one short token | `impl/notation.py` |
| **BZT-R32 / BZT-F** | a 32-bit numeric *format*, not a compressor | `v2-yadro-halqa/`, book ch. 4 |

## 3. What is proven, what is measured, what is a hypothesis

I separate my claims into four classes. This is the most important section of this
page, because it is where a reviewer should start.

| Class | Example | Status |
|---|---|---|
| **Proved** | 43.2-bit lower bound (44 bit rounded up) for a random number below 10¹³ (Shannon); BZT-R32 guarantee `\|d̂ − d\| ≤ 2⁻²⁴·d`; fixed32 and BZT-R32 cross at `d ≈ 0.002` | written out with proofs in the book |
| **Measured here** | 13.89 → 5.50 B (2.53×); sequential IDs 11.0×; low-cardinality 8.71×; BZT-30 3.75 B/value; C kernel 95.2 M writes/s, 84.6 M reads/s | logs in `experiments/` |
| **Hypothesis** | "10× on arbitrary data"; Neuro-BZT accuracy gains for neural weights | **not claimed as a result** |
| **Rejected** | the 10×/1000× claims of the earlier "BZT 1.0 package" | refuted in `docs/15` |

I also publish what did **not** work: a data race in `pack30` (found and fixed),
an inconsistent baseline in the first audit, and a Python prototype that is 15×
slower than the C kernel.

## 4. Measured results

### Against existing algorithms (random numbers, `0 … 10¹³−1`, i.e. up to 13 digits)

| Method | bytes/record | Saving | Decode speed |
|---|---|---|---|
| text / json | 13.89 | 1.00× | — |
| gzip | 6.72 | 2.07× | — |
| xz | 6.25 | 2.22× | — |
| varint | 6.56 | 2.12× | 893k/s |
| Elias delta | 6.53 | 2.13× | 85k/s |
| Golomb-Rice | 5.62 | 2.47× | 97k/s |
| **B-codec (bit-pack)** | **5.50** | **2.53×** | **1 394k/s** |

The information-theoretic bound is 5.40 bytes (43.2 bit); the codec sits at 44 bit.
It is simultaneously the smallest **and** the fastest of the compared methods.

One digit up, nothing changes but the ceiling — measured through the same codec
(`python3 impl/bench.py`, section 0):

| Band | As text | B-codec | Saving | Bound |
|---|---|---|---|---|
| `0 … 10¹³−1` (≤ 13 digits) | 13.89 B | **5.50 B** (44 bit) | 2.53× | 5.40 B (43.19 bit) |
| `0 … 10¹⁴−1` (≤ 14 digits) | 14.89 B | **5.88 B** (47 bit) | 2.53× | 5.81 B (46.51 bit) |

The ratio is flat because it is the log of the alphabet, not a property of the codec.

### When the data has structure

| Data | As text | B-codec | Saving |
|---|---|---|---|
| Sequential IDs | 11.00 | **1.00** | **11.0×** |
| Timestamps (60 s) | 11.00 | **1.00** | **11.0×** |
| Prices (2 decimals) | 6.00 | **1.75** | **3.43×** |
| 200k records, 1000 distinct values | 10.88 | **1.25** | **8.71×** |
| 10 numbers → 1 B-number | 108 | **42** | **2.57×** |

### Fixed-window format (BZT-30) and a learned model

| Method | bytes/value | Write | Read |
|---|---|---|---|
| `uint32` (struct) | 4.00 | 48.4M/s | 28.4M/s |
| BZT-30 (Python) | 3.75 | 1.58M/s | 1.83M/s |
| **BZT-30 (C kernel)** | **3.75** | **95.2M/s** | **84.6M/s** |

BZT-30 is 6.25 % smaller than `uint32` and about 3× smaller than text/JSON, and the
C kernel is 2–3× **faster** than the `uint32` baseline. A simple arithmetic coder with
a learned model reaches the empirical entropy within 1–3 % (`impl/model.py`).

## 5. BZT-R32 — what is new in the 6th edition

BZT-R32 is a 32-bit numeric format in which the sign bit becomes a **side flag**:

- for `x ≤ 0.5` it behaves exactly like float32 (`s = 0`, `d = x`);
- for `x > 0.5` it stores the **distance to 1**, `d = 1 − x`, instead of `x`.

Consequences, all proved in the book:

- relative error is bounded by `|d̂ − d| ≤ 2⁻²⁴ · d` — uniform over the whole domain;
- for values near 1, BZT-R32 is **22× more accurate** than fixed32;
- for uniformly spread values, fixed32 is **86× more accurate** than BZT-R32;
- no extra bit is spent: the code count is still 2³¹.

The trade-off is deliberate and stated openly: it is a format for quantities that live
near a boundary (residuals, probabilities, normalised ratios), **not** a universal
replacement for float32. `BZT-F` generalises the same construction to an arbitrary
integer interval (frame-of-reference).

## 6. Where this can matter

I do not claim that this replaces compression as a field. These are the places where I
believe it is worth an independent test:

1. **Data engineering.** Order IDs, transaction IDs, timestamps, prices and hashes are
   exactly the data with structure: 2.5–11× less storage and faster transfer, with a
   lossless round-trip guaranteed by tests.
2. **Scientific data.** Arrays and sensor streams often live inside a narrow interval;
   a frame-of-reference format (BZT-F) is the natural encoding there. This needs a fair
   benchmark against ZFP/SZ3 on real arrays, which I have specified but not yet run.
3. **Numerical computing.** A format with uniform *relative* error near 1 is useful for
   residuals and probabilities, where float32 loses precision exactly where the value
   matters most.
4. **Teaching.** The core-and-ring notation is a compact way to explain positional
   number systems, error bounds and entropy in one picture.

## 7. Honest limits

- **The 2.5× is a physical limit.** A random number below 10¹³ carries 43.2 bits; no
  algorithm can beat that. I am at 44 bits.
- **10× requires structure.** It is real for sequential IDs, timestamps and low-cardinality
  columns — and impossible for random data. Any claim of "10× on everything" is false.
- **No formal verification, no peer review, no cluster run.** The measurements were made
  on a 4-core VPS and a small sandbox; there is no HPC or QPU experiment behind them.
- **Neuro-BZT is a hypothesis.** The earlier concept code loses the sign with `abs()` and
  drops values above 1. Until that is fixed, no accuracy claim for neural weights is made.

## 8. Tests and reproducibility

```bash
git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git
cd Bekzodjon-Teoriyasi
./verify.sh          # everything: Python tests, notation, C++, glyphs
```

- 58 tests in the repository's own suite; the 6th-edition package re-ran **27 tests
  (13 core + 14 codec/QHCP) — all PASS**.
- CI runs `./verify.sh` on every push, plus a codec smoke test on three datasets.
- Every benchmark number in this page has a log or CSV under `experiments/`.
- Pure Python + a small C file; no native modules, it runs on Termux/Android as well.

## 9. What I am asking from you

1. **Review the mathematics.** Chapters 3–5 of the book contain the proofs. If a proof
   is wrong, I want to know first.
2. **Reproduce the measurements** on your hardware and your data. I will accept any
   result, including a negative one.
3. **Criticise the format specification** (BZT-R32 / BZT-F). Tell me which domain it
   cannot serve.
4. **Collaborate.** A joint benchmark against ZFP/SZ3/zstd on real scientific arrays,
   or an HPC access application, is exactly the next step in my 90-day plan.
5. **Tell me where it breaks.** If a claim falls, I will retract it in the next edition.

## 10. Repository map

```
docs/                20 chapters: idea, goals, entropy, new number types, proofs,
                     algorithms, trillion scale, benchmarks, independent audit, GPU
impl/                reference codec (B-number, B-cell, B-token), benchmarks, 58 tests
hpc/                 C++/OpenMP kernel + Python reference, comparison with zstd/lz4/gzip
glyph/               YGÖABT: a number as a geometric symbol (SVG/PNG) + tests
expert/race_demo.cpp a deterministic demonstration of the data race found in pack30
v2-yadro-halqa/      the 2nd edition: book, code (bzt2/, bzt3/), figures
v6-kitob/            6th edition: the single-volume book (181 pp.) + full package
experiments/         measurement protocol, environment logs, raw results
codecs/              BZT-30, BZT-L and BZT-QHCP codecs with their tests (14 tests)
gns/                 BZT-GNS v0.1: base-12 numerals as a place-node network (prototype)
tools/book/          the reportlab scripts that typeset the books
docs/en/             English mathematical core, one-page summary, outreach plan
docs/uz/murojaat/    application letter, scientific annotation, submission guide (PDF/DOCX)
docs/uz/BIRJA_SINOVI.md  exchange test: price precision, tick boundaries, fees (MD + PDF)
docs/uz/STRATEGIYA_SINOVI.md  10-strategy backtest: fees, IS/OOS, permutation test (MD + PDF)
docs/uz/PORTFEL_SINOVI.md  portfolio test: 10 pairs, $100, selection, bootstrap (MD + PDF + ODS)
docs/arhiv/          the 2025–26 HPC package and theory drafts, kept as an archive
```

## 11. Editions

| Edition | Year | Content | Where |
|---|---|---|---|
| **6** | 2026 | "Single volume" — 181 pages, editions 1–5 in one book + full package | [`v6-kitob/`](v6-kitob/) · [release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) |
| 5 | 2026 | "Core and ring" — 42 pages | [release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | "Core and rings" (BZT-R) — 49 pages | [`v2-yadro-halqa/book/`](v2-yadro-halqa/book/) |
| 1 | 2026 | B-number, B-cell, B-token | [`docs/`](docs/) |

Citation metadata is in [`CITATION.cff`](CITATION.cff). The books are in Uzbek; the code,
the logs and this page are language-neutral.

## Licence

Two licences, because this repository is two things:

- **Code** (`impl/`, `codecs/`, `bztx/`, `bench/`, `glyph/`, `hpc/`, `gns/`, `tools/`) —
  **MIT**, see [`LICENSE`](LICENSE). Embed it, fork it, ship it in a product.
- **The written work** (the books in `v6-kitob/`, the papers in `docs/`, the READMEs) —
  **CC BY 4.0**, as declared in `CITATION.cff`. Quote it with attribution.

Measured data in `data/` is redistributed from NASA SPDF (OMNI2), JPL Horizons and SatNOGS
TLEs under their own terms; the per-source provenance table is in
[`bztx/README.md`](bztx/README.md#1-what-is-actually-measured).

## Contact

- GitHub Issues on this repository — the preferred channel for technical criticism.
- Email: **bekzodjhan@gmail.com**

If you are a professor or a research group and you see a way to test this properly,
please write to me. I answer every message.

*Bekzodjon Xudoyberdiyev, Uzbekistan, 2026.*

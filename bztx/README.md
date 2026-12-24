# BZT-2L — a two-layer codec for real spacecraft telemetry

**Xudoyberdiyev Bekzodjon Xamroqul o'g'li** · 2026-12 · MIT · [o'zbekcha versiya](README.uz.md)

BZT-2L compresses floating-point telemetry streams — orbit state vectors, solar-wind
measurements, attitude quaternions — to a *stated maximum relative error*. It is not a
lossless compressor and it does not pretend to beat ZFP on speed. It wins on ratio, and
this repository documents every idea that did not work as carefully as the ones that did.

---

## 1. What is actually measured

Every number below comes from a script in this directory, on real data, and is stored as
JSON under `results/`. Nothing is estimated.

| Source | Data | Where it comes from |
|---|---|---|
| ISS, GOES-16 | position and velocity, 24 h | SatNOGS TLE + SGP4 propagation |
| Moon, Parker Solar Probe, Voyager 1 | position and velocity | JPL Horizons |
| Parker 2024, Moon 2024 | one year at 1 h | JPL Horizons |
| Voyager 1 2015–2025 | ten years at 1 d | JPL Horizons |
| OMNI2 2015–2024 | `Bz_GSM`, `N_p`, `V_sw`, `P_dyn`, ~87 000 hourly samples each | NASA SPDF, ten yearly files with SHA-256 |

The metric is **compression ratio at a fixed error bound**: bytes of raw `float64` divided
by bytes of the compressed stream, where the reconstruction is guaranteed to stay within
`tolerance × span` of every value, with the span taken per channel. The comparison is ZFP
in tolerance mode, which solves exactly the same problem, plus `float32` as the naive
baseline.

---

## 2. Headline results

### The envelope: 30 real channels, six tolerances

Median over all 30 channels (X, Y, Z, VX, VY, VZ of five objects):

| Allowed error | BZT-2L | ZFP | Lead |
|---|---|---|---|
| 1 % | **19.37×** | 7.31× | 2.65× |
| 0.1 % | **10.77×** | 5.78× | 1.86× |
| 0.01 % | **6.50×** | 4.67× | 1.39× |
| 10⁻⁵ | **4.97×** | 3.78× | 1.32× |
| 10⁻⁶ | **4.01×** | 3.16× | 1.27× |
| 10⁻⁷ | **3.20×** | 2.72× | 1.18× |

There is no crossover: at every tolerance the two-layer scheme is smaller. The lead
narrows as the tolerance tightens, because at 10⁻⁷ the exponent field dominates and both
codecs are close to their format floor.

### One container per object

Six channels of one object share structure. Concatenating them and compressing once —
with ZFP given the same advantage, one 6×N call, each channel normalised to its own span:

| Object | 1 % BZT (ZFP) | 0.1 % | 0.01 % | Lead at 1 % / 0.1 % / 0.01 % |
|---|---|---|---|---|
| ISS | **29.16** (6.69) | 13.61 (5.14) | 7.47 (3.78) | 4.36× / 2.65× / 1.98× |
| GOES-16 | **22.33** (6.91) | 12.26 (5.28) | 7.33 (3.97) | 3.23× / 2.32× / 1.84× |
| Parker | **32.71** (7.60) | 16.32 (5.91) | 9.36 (4.41) | 4.30× / 2.76× / 2.12× |
| Moon | **17.45** (8.11) | 9.82 (6.02) | 6.36 (4.42) | 2.15× / 1.63× / 1.44× |
| Voyager 1 | **41.40** (3.61) | 20.40 (3.11) | 13.05 (2.62) | 11.45× / 6.56× / 4.98× |

### Ten years of solar wind

A 60-day sample says nothing about behaviour across a solar cycle. Ten years of OMNI2,
~87 000 hourly samples per channel, ratio at 1 % / 0.1 % / 0.01 % (ZFP in brackets):

| Channel | Samples | 1 % | 0.1 % | 0.01 % |
|---|---|---|---|---|
| `Bz_GSM` | 87 342 | **13.73** (7.59) | 8.99 (5.60) | 5.73 (4.15) |
| `N_p` | 86 881 | **13.48** (8.26) | 8.04 (5.94) | 5.66 (4.34) |
| `V_sw` | 87 022 | **13.85** (6.02) | 8.48 (4.70) | 5.53 (3.85) |
| `P_dyn` | 87 672 | **18.07** (8.84) | 10.91 (6.25) | 6.89 (4.84) |

Nothing degrades with length. The long series compresses *better* than the 60-day sample
for both codecs, because ten years hold more repetition.

### Long spacecraft series

| Series | Points | Step | 1 % | 0.01 % | 10⁻⁶ |
|---|---|---|---|---|---|
| Parker 2024 | 8 785 | 1 h | **25.69** (7.77) | 7.81 (4.74) | 4.50 (3.19) |
| Moon 2024 | 8 785 | 1 h | **17.84** (7.12) | 6.16 (4.61) | 3.89 (3.06) |
| Voyager 1 2015–2025 | 3 654 | 1 d | **66.44** (6.21) | 38.06 (4.08) | 10.65 (3.17) |

The Voyager figure is real and *easy*: a daily deep-space cruise is a near-linear ramp.
It is quoted to show that length helps, not as a typical result.

### Against `float32`

At the error `float32` already carries (half a unit in the last place), BZT-2L needs
**0.69× of `float32`'s bytes** — a median 1.45× smaller for the same accuracy, and the
reconstruction stays inside a bound instead of drifting.

---

## 3. How it works

1. Split the stream into blocks (512 … 16 384 values, chosen by search).
2. For each block, store `lo` and `hi`. Map every value to `d ∈ [0, 1]`, its distance to
   the *nearer* of the two hulls.
3. Encode `d` through a 5-bit exponent field: `k` significant bits, `k − 1` mantissa bits.
   Values at the hull are exact; the taper pins anything at the hull to 2⁻³² of the range.
4. One side bit says which hull the value came from.
5. Shuffle to bit-plane order and hand the result to LZMA (or brotli, or zlib).
6. A residual layer patches the few values that need more than the taper allows.
7. `encode_best` bisects over block size and bit count to hit a tolerance with the smallest
   stream, up to 37 bits — above that the taper's precision floor makes more bits useless.

The C kernel in `native/` is byte-identical to the Python encoder (5 596 578 bytes, both)
and runs at 224 MB/s encode / 347 MB/s decode on four threads. **ZFP is still faster**
(294 MB/s); we win on ratio, not on speed, and say so.

---

## 4. What we rejected — and the measurement that killed it

This section is the reason to trust the rest.

| Idea | Why it looked right | What the measurement said |
|---|---|---|
| Splitting into 4 or 8 segments | non-stationary data should want local ranges | 6.71× (4 segments) vs 10.32× for one block — rejected |
| An 8-bit base | a wider base should beat a 9-bit one at tight tolerance | 5.15× vs 7.16× — rejected |
| A 6-bit exponent field | the 2⁻³² taper floor looked like the limit | +1 bit per value at *every* tolerance, identical size — rejected |
| The exponent as its own stream | "the exponent is nearly constant, run-length it" | it is the **largest** part of the base (2 964 of 3 384 bytes); splitting is 0.8–39 % worse — rejected |
| A synthetic slew profile | we had no real slew data and wanted the row | it compressed to 250×, which only proves LZMA likes piecewise-constant signals — **deleted, never published** |
| A "crossover" at tight tolerance | the v1.5 code lost at 10⁻⁴ | it was a search artefact (an 18-bit cap), not a codec property — fixed |

Two real defects in our own codec were also found by bit accounting and fixed: block
min/max mis-encoded by `frexp(0)`, and a carry that sent `d = 0.4995` to `0.125`.

The full record, including the mistakes, is in [`../docs/en/BZT_X_AUDIT.md`](../docs/en/BZT_X_AUDIT.md).

---

## 5. What is still missing

* **Real slew attitude.** We have no spacecraft attitude telemetry with manoeuvres. An LRO
  CK kernel was downloaded and verified real (unit-norm quaternions), but the official
  reader needs `SCLK_DATA_TYPE_85`, which NAIF's LRO area does not ship. **No slew claim
  is made** — see §6.15 of the whitepaper.
* **Speed.** The Python path is 32 MB/s; the C kernel is single-channel only.
* **The container change is a recommendation**, not implemented in the format.
* **No streaming or partial decode**: the stream is decoded whole.

---

## 6. Reproduce

```bash
pip install numpy matplotlib reportlab pytest numcodecs zfpy zstandard brotli sgp4

python3 -m pytest bztx/tests -q          # 38 tests, < 2 s
python3 -m bztx.run_all                  # every experiment, ~7 min
python3 -m bztx.orbital                  # ISS / GOES-16 / Moon / Parker / Voyager
python3 -m bztx.orbital_long             # one year and ten years
python3 -m bztx.omni_long                # ten-year OMNI2 (downloads ~110 MB once)
python3 -m bztx.backend_envelope         # backends and the multi-channel container
python3 -m bztx.bitplanes                # why the exponent is not its own stream
python3 -m bztx.mission                  # LVLH quaternions from real state vectors
```

`results/` is written by these commands and committed, so the numbers in the paper can be
diffed against the numbers the code produces.

---

## 7. Layout

```
bztx/
  twolayer.py        the codec: encode, decode, encode_best, taper floor
  bitacct.py         bit accounting — how the stream splits into base/residual/header
  orbital.py         Horizons and TLE fetchers, real state vectors
  orbital_long.py    one-year and ten-year series
  omni_long.py       ten-year OMNI2 extraction with SHA-256 per raw file
  mission.py         LVLH quaternions and gaps from real state vectors
  realdat.py         envelope over real spacecraft channels
  block_search.py    block and bit search behaviour
  bitplanes.py       the exponent-stream experiment (rejected)
  backends.py        five entropy backends on the same streams
  backend_envelope.py  envelope per backend, multi-channel container
  native/            C kernel, byte-identical to Python
  tests/             38 tests
  results/           every number quoted above, as JSON
docs/en/             whitepaper, audit, math verification, proposals, prior art, PDF
data/                small data only: OMNI2 npz, Horizons provenance, kernel manifest
```

---

## 8. Citation

```bibtex
@misc{bztx2026,
  author = {Xudoyberdiyev, Bekzodjon Xamroqul o'g'li},
  title  = {BZT-2L: a two-layer taper codec for real spacecraft telemetry},
  year   = {2026},
  note   = {Verified against ZFP on 30 real channels, ten years of OMNI2 and
            year/decade Horizons series},
  url    = {https://github.com/bekzodjhan/Bekzodjon-Teoriyasi}
}
```

MIT licensed. Issues and counter-examples are welcome — a stream where this codec loses to
ZFP is more useful to us than another confirmation.

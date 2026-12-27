# BZT-2L — a two-layer codec for real spacecraft telemetry

**Xudoyberdiyev Bekzodjon Xamroqul o'g'li** · 2026-12 · MIT · **v2.0** · [o'zbekcha](README.uz.md)

BZT-2L compresses floating-point telemetry — orbit state vectors, solar-wind measurements,
attitude quaternions — to a *stated maximum relative error*. It is not lossless, and it
does not beat ZFP on speed. It wins on ratio, and this directory documents every idea that
did **not** work as carefully as the ones that did.

> **Status in one line:** the codec, the container and the numbers are done; one item
> (real slew attitude) is **closed** because no public reader exists; nothing in this
> repository claims more than it measured.

---

> **Correction (2026-12-27).** The comparisons below are against ZFP only. SZ3 and BZT-P compress this data better: see [the report](../docs/HISOBOT_2026-12-27.md) (Uzbek).

## 1. What is actually measured

Every number below is produced by a script in this directory, on real data, and stored as
JSON under `results/`. Nothing is estimated.

| Source | Data | Provenance |
|---|---|---|
| ISS, GOES-16 | position and velocity, 24 h | SatNOGS TLE + SGP4 |
| Moon, Parker Solar Probe, Voyager 1 | position and velocity | JPL Horizons |
| Parker 2024, Moon 2024 | one year at 1 h | JPL Horizons |
| Voyager 1 2015–2025 | ten years at 1 d | JPL Horizons |
| OMNI2 2015–2024 | `Bz_GSM`, `N_p`, `V_sw`, `P_dyn`, ~87 000 hourly samples each | NASA SPDF, ten yearly files, SHA-256 per file |

The metric is **compression ratio at a fixed error bound**: raw `float64` bytes divided by
compressed bytes, where every reconstructed value must stay within `tolerance × span` of
the original, with the span taken per channel. The reference is **ZFP** in tolerance mode,
which solves exactly the same problem; `float32` is the naive baseline.

---

## 2. Results

### 2.1 The envelope — 30 real channels, six tolerances

Median over all 30 channels (X, Y, Z, VX, VY, VZ of five objects).

**Read the protocol before the number.** BZT-2L is a transform: every ratio below runs its
output through LZMA-6. ZFP is a complete codec, so the fair comparison gives ZFP the same
backend. *Published lead* is the historical number comparing wrapped BZT against **raw**
ZFP; *symmetric lead* is the one to quote. Both come from
`python3 -m bztx.backend_envelope`, rendered here by `python3 -m bztx.render_tables`.

<!-- table:envelope begin -->
| Allowed error | BZT-2L | ZFP (raw) | published lead | ZFP + LZMA-6 | symmetric lead |
|---|---|---|---|---|---|
| 1 % | **19.37×** | 7.31× | 2.65× | 12.55× | **1.54×** |
| 0.1 % | **10.77×** | 5.78× | 1.86× | 8.31× | **1.30×** |
| 0.01 % | **6.50×** | 4.67× | 1.39× | 5.96× | **1.09×** |
| 10⁻⁵ | **4.97×** | 3.78× | 1.32× | 4.42× | **1.12×** |
| 10⁻⁶ | **4.01×** | 3.16× | 1.27× | 3.51× | **1.14×** |
| 10⁻⁷ | **3.20×** | 2.72× | 1.18× | 2.95× | **1.09×** |
<!-- table:envelope end -->

No crossover under either protocol: the two-layer scheme is smaller at every tolerance. The
lead narrows as the tolerance tightens, because at 10⁻⁷ both codecs approach their format
floor. The distance between the two lead columns is the entropy stage itself: 2.65× against
raw ZFP is 1.54× once ZFP is allowed to be wrapped as well.

### 2.2 The object container — shipped in v2.0

Six channels of one object share structure, so they are compressed **together**, into one
file, by `bztx/container.py`. Measured through the shipped path with the best backend for
each codec; the bracket is ZFP's 6×N call, each channel normalised to its own span and
wrapped in **that same backend** — the symmetric protocol above.

<!-- table:container begin -->
| Object | 1 % BZT (ZFP) | 0.1 % BZT (ZFP) | 0.01 % BZT (ZFP) | lead at 1 % / 0.1 % / 0.01 % |
|---|---|---|---|---|
| ISS | 29.20 (13.04) | 13.70 (8.71) | 7.48 (5.59) | 2.24× | 1.57× | 1.34× |
| GOES16 | 21.15 (11.42) | 11.83 (7.90) | 7.20 (5.57) | 1.85× | 1.50× | 1.29× |
| Parker | 31.13 (17.62) | 15.91 (10.94) | 9.24 (7.13) | 1.77× | 1.45× | 1.30× |
| Moon | 16.48 (12.00) | 9.56 (8.19) | 6.24 (5.69) | 1.37× | 1.17× | 1.10× |
| Voyager1 | 36.72 (15.37) | 19.35 (8.94) | 12.59 (6.15) | 2.39× | 2.16× | 2.05× |
<!-- table:container end -->

The container sits within ±2 % of the per-channel experiment, because its own JSON header
is inside the compressed stream — the honest price of a self-describing file. The format
verifies itself: encoding decodes every channel and raises if a bound broke; decoding
refuses a foreign magic, an unknown version, a truncated payload or a mismatched channel.

```bash
python3 -m bztx.container encode data/orbital/ISS.npz -o iss.bzto --tol 1e-2
python3 -m bztx.container decode iss.bzto -o iss.npz
```

### 2.3 Ten years of solar wind

A 60-day sample says nothing across a solar cycle. Ten years of OMNI2, ~87 000 hourly
samples per channel, ratio at 1 % / 0.1 % / 0.01 % (ZFP in brackets):

| Channel | Samples | 1 % | 0.1 % | 0.01 % |
|---|---|---|---|---|
| `Bz_GSM` | 87 342 | **13.73** (7.59) | 8.99 (5.60) | 5.73 (4.15) |
| `N_p` | 86 881 | **13.48** (8.26) | 8.04 (5.94) | 5.66 (4.34) |
| `V_sw` | 87 022 | **13.85** (6.02) | 8.48 (4.70) | 5.53 (3.85) |
| `P_dyn` | 87 672 | **18.07** (8.84) | 10.91 (6.25) | 6.89 (4.84) |

Nothing degrades with length; the long series compresses *better* than the short one for
both codecs, because ten years hold more repetition.

### 2.4 Long spacecraft series

| Series | Points | Step | 1 % | 0.01 % | 10⁻⁶ |
|---|---|---|---|---|---|
| Parker 2024 | 8 785 | 1 h | **25.69** (7.77) | 7.81 (4.74) | 4.50 (3.19) |
| Moon 2024 | 8 785 | 1 h | **17.84** (7.12) | 6.16 (4.61) | 3.89 (3.06) |
| Voyager 1 2015–2025 | 3 654 | 1 d | **66.44** (6.21) | 38.06 (4.08) | 10.65 (3.17) |

The Voyager figure is real and **easy** — a daily deep-space cruise is a near-linear ramp.
It is quoted to show that length helps, never as a typical result.

### 2.5 Against `float32`

At the error `float32` already carries, BZT-2L needs **0.69× of its bytes** — a median
1.45× smaller for the same accuracy, with a bound instead of drift.

### 2.6 Speed, stated honestly

| Path | Encode | Decode |
|---|---|---|
| Python | 32 MB/s | 22 MB/s |
| C kernel, 1 thread | 164 MB/s | 280 MB/s |
| C kernel, 4 threads | 224 MB/s | 347 MB/s |
| ZFP | **294 MB/s** | 242 MB/s |

The C kernel is byte-identical to Python (5 596 578 bytes, both) and 7× faster than it,
but **ZFP is still faster than us**. We win on ratio, not on speed.

---

## 3. How it works

1. Split the stream into blocks (512 … 16 384 values, chosen by search).
2. Store `lo` and `hi` per block; map each value to `d ∈ [0, 1]`, its distance to the
   *nearer* hull.
3. Encode `d` through a 5-bit exponent field: `k` significant bits, `k − 1` mantissa bits.
   Hull values are exact; the taper pins anything at the hull to 2⁻³² of the range.
4. One side bit records which hull the value came from.
5. Shuffle to bit-plane order; hand the result to LZMA, brotli or zlib.
6. A residual layer patches the few values needing more than the taper allows.
7. `encode_best` bisects over block size and bit count to meet a tolerance with the
   smallest stream, up to 37 bits — beyond that the taper floor makes bits useless.

The container (`bztx/container.py`) wraps steps 1–7 for every channel of one object:

```
"BZTO" | version u8 | nchan u8 | tol f8 | header_len u32 | header JSON | payload
```

`header` carries each channel's name, sample count, span and stream length; `payload` is
the streams back to back; the whole thing is compressed **once**.

---

## 4. What we rejected — and the measurement that killed it

This section is why the rest is believable.

| Idea | Why it looked right | What the measurement said |
|---|---|---|
| 4 or 8 segments | non-stationary data wants local ranges | 6.71× (4 segments) vs 10.32× (one block) — rejected |
| 8-bit base | a wider base should beat 9-bit at tight tolerance | 5.15× vs 7.16× — rejected |
| 6-bit exponent field | the 2⁻³² floor looked like the limit | +1 bit per value at *every* tolerance, same size — rejected |
| Exponent as its own stream | "the exponent is nearly constant, run-length it" | it is the **largest** part of the base (2 964 of 3 384 bytes); splitting is 0.8–39 % worse — rejected |
| Synthetic slew profile | no real slew data, and the row was wanted | compressed to 250×, which only proves LZMA likes piecewise-constant signals — **deleted, never published** |
| "Crossover" at tight tolerance | v1.5 lost at 10⁻⁴ | a search artefact (18-bit cap), not a codec property — fixed |

Two real defects in our own codec were found by bit accounting and fixed: block min/max
mis-encoded through `frexp(0)`, and a carry that sent `d = 0.4995` to `0.125`.

Full record, mistakes included: [`../docs/en/BZT_X_AUDIT.md`](../docs/en/BZT_X_AUDIT.md).

---

## 5. Status

| Area | State |
|---|---|
| Envelope vs ZFP, 30 channels | **done** — 1.54× at 1 % symmetric (2.65× vs raw ZFP), 1.09–1.30× below 1 % |
| Ten-year OMNI2 | **done** — 1.38–2.05× |
| Year and decade Horizons series | **done** |
| Object container | **shipped** — `bztx/container.py` + CLI, 1.37–2.39× symmetric |
| `float32` comparison | **done** — 0.69× of its bytes |
| C kernel | byte-identical; single-channel only |
| Real slew attitude | **closed** — no public reader (see below) |
| Streaming / partial decode | not implemented |
| Speed vs ZFP | **we lose** (224 vs 294 MB/s) |

**Why the attitude item is closed.** Three sessions tried three routes: ESA Swarm (host
unreachable, archive needs EO Sign-In), GFZ ISDC (registration wall), NAIF SPICE (open —
and the LRO CK was downloaded and verified to contain real unit-norm quaternions, but the
official reader needs `SCLK_DATA_TYPE_85`, which NAIF's LRO area does not ship, and the
record layout varies 5/7/8 doubles across segments). No synthetic profile is substituted.
The paper therefore makes **no claim, and no estimate, about slew-heavy attitude**.

---

## 6. Reproduce

```bash
pip install numpy matplotlib reportlab pytest numcodecs zfpy zstandard brotli sgp4

python3 -m pytest bztx/tests -q          # 41 tests, ~3 s
python3 -m bztx.run_all                  # every experiment, ~7 min
python3 -m bztx.container bench          # the shipped container path
python3 -m bztx.orbital                  # ISS / GOES-16 / Moon / Parker / Voyager
python3 -m bztx.orbital_long             # one year and ten years
python3 -m bztx.omni_long                # ten-year OMNI2 (~110 MB download, once)
python3 -m bztx.backend_envelope         # backends and the container experiment
python3 -m bztx.bitplanes                # why the exponent is not its own stream
python3 -m bztx.mission                  # LVLH quaternions from real state vectors
```

`results/` is written by these commands and committed, so any number in this file can be
diffed against the number the code produces.

---

## 7. Layout

```
bztx/
  twolayer.py         the codec: encode, decode, encode_best, taper floor
  container.py        one object -> one compressed file (BZTO), with a CLI
  bitacct.py          bit accounting: base / residual / header
  orbital.py          Horizons and TLE fetchers, real state vectors
  orbital_long.py     one-year and ten-year series
  omni_long.py        ten-year OMNI2 extraction, SHA-256 per raw file
  mission.py          LVLH quaternions and gaps from real state vectors
  realdat.py          envelope over real spacecraft channels
  block_search.py     block and bit search behaviour
  bitplanes.py        the exponent-stream experiment (rejected)
  backends.py         five entropy backends on the same streams
  backend_envelope.py envelope per backend, container experiment
  native/             C kernel, byte-identical to Python
  tests/              41 tests
  results/            every number quoted here, as JSON
docs/en/              whitepaper, audit, math verification, proposals, prior art, PDF
data/                 small data only: OMNI2 npz, Horizons provenance, kernel manifest
```

---

## 8. Citation

```bibtex
@misc{bztx2026,
  author = {Xudoyberdiyev, Bekzodjon Xamroqul o'g'li},
  title  = {BZT-2L: a two-layer taper codec for real spacecraft telemetry},
  year   = {2026},
  note   = {v2.0. Verified against ZFP on 30 real channels, ten years of OMNI2
            and year/decade Horizons series},
  url    = {https://github.com/bekzodjhan/Bekzodjon-Teoriyasi}
}
```

MIT licensed. A stream where this codec loses to ZFP is more useful to us than another
confirmation — open an issue with the data.

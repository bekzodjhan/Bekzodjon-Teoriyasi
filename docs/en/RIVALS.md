# Rival register

A claim of the form "better than ZFP" is not a claim about compression; it is a claim about
one baseline from 2014. This file exists so that every direction BZT-X could be judged in has
a **named opponent, a number, and a next algorithm** — and so that the directions where BZT
loses are written down next to the ones where it wins.

Owner: Bekzodjon. Every number in this file is rendered from
`bztx/results/rivals.json` (`python3 -m bztx.rivals`) or `bztx/results/backend_envelope.json`;
`python3 -m bztx.render_tables --check` fails if a table and its JSON drift apart.

## The protocol, before any number

Three things decide who wins a compression comparison, and all three used to be implicit:

1. **The error target.** BZT-2L's tolerance is a fraction of the channel's *span*. SZ3 in
   `REL` mode is allowed 1 % of each *value* — for an orbital position that is up to 3× more
   absolute error than 1 % of the span. Every rival here is therefore asked for the same
   **absolute** bound, `bound = tol × span` (SZ3 `ABS`, ZFP `tolerance`, BZT `rel_tol`).
   Delivered error is then re-measured from the reconstruction, never trusted from the
   setting; `bztx/tests/test_rivals.py` asserts no row exceeds its bound.
2. **The entropy backend.** BZT-2L is never shipped raw: its bit-planes always go through
   LZMA-6. So ZFP and SZ3 are measured twice — raw and with LZMA-6 on their own output — and
   the wrapped column is the one that counts.
3. **The channel set.** Ten years of one channel is an anecdote. Everything below is the
   same 30 channels (X, Y, Z, VX, VY, VZ of ISS, Parker, Moon, Voyager 1, Metop-B) that the
   envelope tables use.

## A. Ratio at equal error

<!-- table:rivals begin -->
| Channel | 1 % BZT-2LP | 1 % SZ3 | lead | 0.1 % BZT-2LP | 0.1 % SZ3 | lead | 0.01 % BZT-2LP | 0.01 % SZ3 | lead | 10⁻⁵ BZT-2LP | 10⁻⁵ SZ3 | lead |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ISS.X` | 95.9× | 139.4× | <1.45× | 59.0× | 69.4× | <1.18× | 33.3× | 27.5× | >1.21× | 25.9× | 43.1× | <1.67× |
| `ISS.Y` | 98.2× | 146.5× | <1.49× | 64.5× | 61.7× | >1.05× | 35.3× | 71.1× | <2.01× | 26.5× | 43.1× | <1.63× |
| `ISS.Z` | 130.7× | 128.0× | >1.02× | 58.5× | 59.8× | <1.02× | 36.8× | 28.5× | >1.29× | 28.0× | 21.5× | >1.30× |
| `ISS.VX` | 92.0× | 78.9× | >1.17× | 63.4× | 68.6× | <1.08× | 34.9× | 70.8× | <2.03× | 26.2× | 39.4× | <1.50× |
| `ISS.VY` | 131.7× | 124.3× | >1.06× | 57.7× | 71.4× | <1.24× | 38.3× | 28.2× | >1.36× | 29.6× | 21.6× | >1.37× |
| `ISS.VZ` | 97.1× | 126.1× | <1.30× | 64.7× | 59.8× | >1.08× | 35.1× | 70.5× | <2.01× | 26.4× | 39.5× | <1.50× |
| `GOES16.X` | 56.5× | 40.0× | >1.41× | 61.0× | 43.0× | >1.42× | 35.7× | 28.5× | >1.25× | 23.4× | 17.4× | >1.35× |
| `GOES16.Y` | 80.1× | 56.5× | >1.42× | 40.4× | 44.3× | <1.10× | 32.7× | 28.5× | >1.14× | 25.5× | 17.1× | >1.50× |
| `GOES16.Z` | 62.3× | 40.6× | >1.54× | 63.0× | 28.5× | >2.21× | 35.8× | 28.5× | >1.25× | 22.7× | 17.4× | >1.31× |
| `GOES16.VX` | 78.4× | 56.5× | >1.39× | 38.3× | 43.0× | <1.12× | 30.7× | 28.8× | >1.07× | 25.3× | 16.9× | >1.50× |
| `GOES16.VY` | 55.4× | 40.0× | >1.38× | 60.0× | 42.4× | >1.42× | 37.7× | 28.8× | >1.31× | 23.3× | 17.4× | >1.34× |
| `GOES16.VZ` | 60.0× | 39.5× | >1.52× | 43.7× | 43.7× | >1.00× | 32.8× | 28.0× | >1.17× | 23.3× | 16.9× | >1.38× |
| `Parker.X` | 168.2× | 82.3× | >2.04× | 77.9× | 106.7× | <1.37× | 47.4× | 80.0× | <1.69× | 47.6× | 51.9× | <1.09× |
| `Parker.Y` | 114.1× | 115.2× | <1.01× | 55.5× | 94.5× | <1.70× | 57.0× | 64.7× | <1.13× | 38.1× | 35.8× | >1.06× |
| `Parker.Z` | 104.8× | 117.6× | <1.12× | 108.2× | 96.0× | >1.13× | 54.4× | 64.7× | <1.19× | 38.0× | 78.9× | <2.08× |
| `Parker.VX` | 162.3× | 122.6× | >1.32× | 82.9× | 104.8× | <1.26× | 50.7× | 81.2× | <1.60× | 54.9× | 47.6× | >1.15× |
| `Parker.VY` | 134.0× | 81.2× | >1.65× | 67.8× | 99.3× | <1.47× | 60.5× | 72.0× | <1.19× | 52.7× | 44.0× | >1.20× |
| `Parker.VZ` | 139.7× | 80.0× | >1.75× | 66.8× | 101.1× | <1.51× | 66.8× | 72.9× | <1.09× | 54.1× | 45.0× | >1.20× |
| `Moon.X` | 56.2× | 40.8× | >1.38× | 58.4× | 43.2× | >1.35× | 35.3× | 28.1× | >1.26× | 24.1× | 14.8× | >1.63× |
| `Moon.Y` | 81.0× | 57.3× | >1.41× | 39.3× | 44.4× | <1.13× | 29.9× | 28.9× | >1.04× | 25.7× | 15.8× | >1.63× |
| `Moon.Z` | 80.5× | 40.8× | >1.97× | 42.2× | 43.8× | <1.04× | 28.6× | 28.4× | >1.01× | 25.5× | 15.2× | >1.68× |
| `Moon.VX` | 76.4× | 58.4× | >1.31× | 41.1× | 44.4× | <1.08× | 32.4× | 29.2× | >1.11× | 26.0× | 15.7× | >1.66× |
| `Moon.VY` | 60.2× | 56.2× | >1.07× | 56.7× | 43.2× | >1.31× | 36.0× | 28.4× | >1.27× | 24.6× | 15.8× | >1.56× |
| `Moon.VZ` | 57.0× | 56.2× | >1.01× | 57.0× | 42.5× | >1.34× | 35.3× | 28.6× | >1.23× | 23.7× | 15.5× | >1.53× |
| `Voyager1.X` | 124.3× | 64.9× | >1.91× | 128.4× | 59.6× | >2.15× | 64.6× | 62.2× | >1.04× | 58.7× | 57.3× | >1.03× |
| `Voyager1.Y` | 155.8× | 66.4× | >2.35× | 80.1× | 52.2× | >1.53× | 97.4× | 63.5× | >1.53× | 98.2× | 59.6× | >1.65× |
| `Voyager1.Z` | 177.1× | 56.2× | >3.15× | 99.1× | 62.2× | >1.59× | 95.8× | 60.9× | >1.57× | 93.5× | 58.4× | >1.60× |
| `Voyager1.VX` | 64.2× | 63.5× | >1.01× | 53.1× | 54.1× | <1.02× | 31.3× | 40.0× | <1.28× | 25.7× | 26.1× | <1.02× |
| `Voyager1.VY` | 66.4× | 43.6× | >1.52× | 50.8× | 53.1× | <1.05× | 29.4× | 40.6× | <1.38× | 29.9× | 25.2× | >1.19× |
| `Voyager1.VZ` | 77.9× | 45.0× | >1.73× | 68.0× | 55.1× | >1.23× | 35.6× | 42.3× | <1.19× | 24.0× | 27.6× | <1.15× |
<!-- table:rivals end -->

Medians over the 30 channels, BZT-2LP against SZ3-wrapped, with the paired per-channel record:

<!-- table:rival_summary begin -->
| tol | BZT-2LP median | SZ3 median | BZT-2LP wins | median lead | worst cell |
|---|---|---|---|---|---|
| 1 % | 86.5× | 61.0× | 25/30 | 1.39× | 0.67× |
| 0.1 % | 59.5× | 54.6× | 13/30 | 0.98× | 0.59× |
| 0.01 % | 35.7× | 34.6× | 18/30 | 1.05× | 0.49× |
| 10⁻⁵ | 26.1× | 25.6× | 22/30 | 1.30× | 0.48× |
| 10⁻⁶ | 17.3× | 17.9× | 19/30 | 1.31× | 0.45× |
<!-- table:rival_summary end -->

Read that table honestly:

* **Against ZFP the margin is real and large** — 86.5× against 12.5× at 1 % — but ZFP is a
  fixed-rate block codec, and beating it was never the hard part.
* **Against SZ3 the result is a split decision, not a rout.** At 1 % (the tolerance a 10-bit
  telemetry channel can actually use) BZT-2LP wins 25 of 30 channels with a 1.39× median
  lead. At 0.1 % it is a coin flip (13/30, median 0.98×). Above that it wins most channels
  again, but individual cells lose by up to 2.2×. There is no tolerance at which BZT-2LP is
  unbeatable.
* The **shipped taper (BZT-2L, 19.4× median at 1 %) is 3.1× behind SZ3 and loses on all 30
  channels**; the predictive stage buys 4.3–5.5× over it at every tolerance. That is the
  measurement that made this file necessary: the shipped codec had only ever been compared
  against fixed-rate ZFP.

## B. Directions where ratio is not the axis

| Direction | Who wins today | Evidence | What would flip it |
|---|---|---|---|
| Binary size / header | BZT-X (28-byte header, `bztx/predictive.py`) | `HEADER.size` = 28; SZ3 and ZFP carry per-stream metadata and a config blob | nothing to do — keep the header flat |
| Random access to one sample | **SZ3, ZFP** | both decode a block independently; a BZT-2LP stream is one LZMA body, so any read costs a full decompress | block index + per-block wrapper (C3) |
| Streaming / parallel decode | **SZ3** | BZT-2LP is sequential by construction: `x̂_i` needs `x̂_{i-1}`, `x̂_{i-2}` | predictor reset per block (C4) |
| Pointwise error guarantee | tie | SZ3 `ABS` and ZFP fixed-accuracy are pointwise too; BZT-2LP is pointwise by construction, `\|x̂-x\| ≤ step/2` | drop the "bound instead of drift" line about rivals — it is parity, not superiority |
| Lossless float compression | **FPC** (Burtscher) on raw bytes | BZT-30 is a decimal codec, not a float-bytes one; on `float64` bytes LZMA-9 reaches only 1.2× (measured, `lzma9_raw_bytes`) | FPC-style XOR prediction (C5) |
| High-entropy / noise channels | nobody | at 1 % on noise BZT-2LP degenerates to a fixed 2-bit grid, SZ3 to its unpredictable-data path; both land near 1.2–2× | nothing — say "incompressible" and move on |
| Decode speed | **SZ3** | SZ3 decodes at GB/s in C++; `bztx/predictive.py` is a scalar Python loop and is not in the same class | C implementation; not a paper claim until measured |
| Energy per byte | unknown (nobody measures it) | — | needs a counter; open |

## C. Algorithms that would beat the remaining rivals

Each item is a formula plus the measured headroom it would capture. None of them is in the
shipped codec yet; that is the point of writing them here.

### C1. Replace fixed-width packing with a range coder (target: SZ3 at 0.1 %)

Today the integer residual stream `q` is packed at `w` bits per value, where `w` is the
per-block width of `q - min(q)`. The information in the block is `H(q)` bits, not `w`:

    gain = 1 − H(q)/w

Measured on the two anchor channels (`bztx.predictive.quantise`, block 1024):

| channel | tol | mean `w` | `H(q)` | headroom |
|---|---|---|---|---|
| ISS.X | 1 % | 2.11 | 1.30 | 38 % |
| ISS.X | 0.1 % | 2.44 | 1.54 | 37 % |
| Parker.X | 1 % | 2.00 | 0.26 | 87 % |
| Parker.X | 0.1 % | 2.33 | 1.30 | 44 % |

A static range coder over the block's own histogram (store the histogram in the header,
`L = ⌈−Σ log₂ p(q_i)⌉ + 4` bytes) captures most of it. Projected: 0.98× → ~1.35× against SZ3
at 0.1 %, and 1.39× → ~2× at 1 %. This is the single highest-value change and it is ~80 lines.

### C2. Tighten the predictor instead of the packer

`q_i = round(r_i/step)` leaves `|x̂−x| ≤ step/2 = tol·span` on every sample, but a *better*
predictor shrinks `|r_i|`, which shrinks `w`. Options, in increasing cost:

* per-block choice among {delta, Lorenzo, linear least-squares} — 2 header bits, uses the
  residual that is already computed;
* a two-pass block: fit `a·sin(ωt)+b` for a channel with a known period (orbital position over
  one revolution) — removes the whole deterministic part;
* DECO-style scaling (SZ3's own trick): quantise `r_i` with a step proportional to `|x_i|`
  when the value is large and the span is not the right scale.

### C3. Random access without giving up the wrapper

Split the stream into `K` blocks of `B` samples, wrap each block independently, and append an
index of `(offset, length)` pairs:

    overhead = 12·K bytes,  seek = one index lookup + one LZMA block decode

Then BZT-2LP matches ZFP's random access at a 12/`B` bytes-per-sample cost, and the
`table:rivals` numbers move by less than 2 % at `B = 4096`.

### C4. Streaming decode

Reset `x̂` at each block boundary and store the two seed values per block:

    extra bytes = 16·K,  error bound unchanged (1) still holds inside each block

The current codec cannot decode chunk `k` before chunk `k−1`; this makes decode embarrassingly
parallel and is a prerequisite for the C implementation in the speed row of §B.

### C5. FPC for the lossless direction

For raw float bytes, predict each 64-bit word as `v_i = c·(v_{i-1} − v_{i-2}) + v_{i-2}`
(finite-context and differential-context predictors, 4-bit selector + leading-zero count).
FPC reports ~1.5–2× on scientific arrays where LZMA-9 gets 1.2× (measured here). This is a
different codec from BZT-X's decimal grid and should be shipped as `bzt-fpc`, not sold as a
mode of the taper.

### C6. What will *not* work

Wrapping SZ3 in LZMA does almost nothing (its output is already entropy coded) — measured in
`rivals.json`, the wrapped and raw SZ3 columns differ by < 1 % on 24 of 30 channels. Any
future claim of the form "SZ3 + our backend" should be checked against that column before it
is written down.

## D. Reproduce

```bash
python3 -m bztx.rivals          # every channel, every tolerance -> results/rivals.json
python3 -m bztx.rivals --quick  # six channels, ~30 s
python3 -m bztx.predictive --self-test
python3 -m bztx.render_tables   # re-render the table above from the JSON
```

`pysz` (SZ3's Python binding) is optional: without it the SZ3 columns render as `—` and the
BZT columns still measure. `rivals.py` refuses to write a file in which *no* rival could be
measured — a comparison table with nothing to compare against is not a result.

# Bekzodjon Theory: status, proofs and strategy

**Author:** Bekzodjon · 2026-12-27 · [O'zbekcha](HOLAT_UZ.md)

## 1. What was done

| Work | Result |
|---|---|
| Review of both public repositories | [full report](HISOBOT_2026-12-27.md) (Uzbek) |
| Bugs fixed | native buffer size, edge inputs, pytest names, LICENSE, container CRC32 and NaN |
| BZT-P codec | [README](../bztp/README.md) |
| Experiment 1: position predicted from velocity | [result](../bztp/VPREDICT.md): criterion not met (0 %, +9.2 %, +10.7 %) |
| Experiment 2: KV cache | **not run**: GPT-2 weights could not be downloaded in this environment |

## 2. Proofs and their limits

**T1. BZT-P error bound.** Step `h = 2·eb·(1 − 2^-20)`, `s = round((x − b)/h)`.
The encoder computes and checks `|b + s·h − x| ≤ eb` for every finite value; if it fails, the block
is stored bit-exactly. The decoder evaluates the same `b + s·h`, so the bound holds on the same
IEEE-754 environment.

**T2. Losslessness.** Differencing 64-bit integers is invertible modulo 2^64, so cumulative
summation restores the original bits.

**T3. Velocity prediction.** `r = q − I(w)` (w = decoded velocity) is stored and `q = r + I(w)` restored. It is exact when
both sides compute the same `I(w)`. Unlike T1 there is no fallback; the benchmark script checks the
bound on every file.

Theorems I1–I12 in `docs/en/MATH_CORE_en.md` were not re-proved in this review.

## 3. Status of the ideas

| Idea | Status |
|---|---|
| Bit packing, mixed radix, "A+1" | works, previously known |
| BZT-2L | measured; BZT-P and SZ3 are stronger |
| BZT-P | measured; a combination of known methods |
| BZT-R32 boundary accuracy | measured; novelty not established |
| Bekzodjon bound | measured; based on the classical χ² expansion |
| Velocity prediction | partial gain, criterion not met |
| "Rings as a quantum measurement tree" | an analogy, not a result |
| Packing many arbitrary numbers into the space of one | impossible |

## 4. Strategy

**Rule.** The criterion is written before the test, the competitor is the strongest one, losses are recorded.

1. **KV cache (Experiment 2).** At the same real byte count (exponents and headers included),
   perplexity and top-1 must be no worse than KIVI or KVQuant. **A tie counts as success**, decided
   before testing: top-1 gap ≤ 0.5 points and perplexity ratio ≤ 1.01. A tie is not novelty.
   Needs a machine with GPT-2 weights. Starting code: QDI `experiments/kv_squeeze`.
   KIVI and KVQuant implementations are not in the repository yet.
2. **Compression.** Test BZT-P on large unseen data (SDRBench, server metrics).
3. **GPS.** Position with a trustworthy error bound on open GNSS logs. Error-free GPS is not a goal.

## 5. Reproduce

```bash
pip install numpy zfpy zstandard h5py hdf5plugin brotli pytest
python3 -m pytest
python3 bztp/bench.py
python3 bztp/bench_vpredict.py
```

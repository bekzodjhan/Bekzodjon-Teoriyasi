# BZT-X — Mathematical verification

Every statement here is checked by `python3 -m bztx.mathcheck`; the raw records are in
`bztx/results/mathcheck.json`. Checks are labelled M1–M13.

## 1. Definitions

```
x ∈ [0,1]           value
d = min(x, 1−x)     distance to the nearer boundary  ("hull distance")
side = [x > 0.5]    which boundary
code = (side << 31) | bits32(d)          BZT-R32
x̂    = side ? 1 − f32(code & 2^31−1) : f32(code & 2^31−1)
```

For the v2 ring code: `n = floor(x)`, `f = x − n`, `d = 1 − f`, ring `k` with step `10^-(k+1)`,
mantissa `m` with `p` decimal digits.

## 2. Theorems

### T1 — rounding bound (M11 PASS)
`|x̂ − x| ≤ d·2^-25` and `|(1−x̂) − (1−x)| ≤ d·2^-25`.

*Proof.* For `x ≤ ½`: `d = x`, no arithmetic before rounding. For `x > ½`: `d = 1 − x` is exact by
Sterbenz (`½ ≤ x ≤ 1 ≤ 2x`). RNE into binary32: `|r − d| ≤ ulp(d)/2 ≤ d·2^-25`. Decode computes
`1 − r`, exact by Sterbenz again (`r ≤ ½`). ∎

Measured worst ratio `|x̂−x|/d = 2^-24.6` over 202 000 points.

### T2 — bit-identity below ½ (M11, Theorem 2 in the whitepaper)
For `x ∈ [0,½]` the code is the binary32 pattern of `x`. Therefore BZT-R32 cannot improve anything
that a float32 store already does in that range. This is why the v2 drift claim is withdrawn.

### T3 — no value format can match T1
A 4-byte format storing `x` with `F` fraction bits has `ε_res ≈ 2^-F·x/d → ∞` as `d → 0`. The
threshold table (below) is the measured form of this statement.

### T4 — monotone key (M13 PASS)
The original encoding is **not** monotone: `encode(0.6) = 0xBECCCCCD > encode(0.9) = 0xBDCCCCCD`.
Storing `~bits32(d)` on the far side gives a strictly monotone uint32 key with identical accuracy
(round-trip error 1.3e-8 on the sweep). Both takum32 and linear takum32 are monotone (checked).

### T5 — ring bound is conditional (M4 CONDITIONAL)
The ring claim `|x̂ − x| ≤ ½·10^-(p+k+1)` assumes the decoded value is not a single binary64.
At `k = 8`, `p = 6` the bound is `5e-16`, while `ulp(101) = 1.4e-14`: the residual is below the
representation before the codec does anything. Condition: `10^-(p+k+1) > ulp(n)/2`.

## 3. Checks

| ID | Claim | Method | Verdict |
|---|---|---|---|
| M1 | `x = n + f`, `n = floor(x)`, `0 ≤ f < 1` | 20 006 values incl. negatives, `-0.0`, `2^53` | PASS |
| M2 | BODY error ≤ `0.5e-6` | 200 001 values in `[-100,100]` | PASS |
| M3 | RING error ≤ `0.5·10^-(p+k+1)` for `\|n\| < 10` | 36 `(n,k)` combinations | PASS |
| M4 | ring bound reachable for every nucleus | compare with `ulp(n+1)` | CONDITIONAL (fails from `n = 100`) |
| M5 | the encoder can receive `101 − 1e-15` | binary64 evaluation | CONDITIONAL (input collapses) |
| M6 | NaN/Inf handled | `ring.encode` | **FAIL** (`ValueError`/`OverflowError`) |
| M7 | a BZT-R code is 49 bits | nucleus bit length | CONDITIONAL (needs `\|n\| < 2^24`) |
| M8 | code order equals value order | `sort_key` + decode, 11 points | PASS |
| M9 | BZT-30 exact on `[1e10,11e9)`, rejects outside | boundary + out-of-domain | PASS |
| M10 | BZT-L lossless on `[0.5,1)`, rejects outside | 20 005 values, bitwise | PASS |
| M11 | BZT-R32 bound `d·2^-25` | 202 000 points | PASS |
| M12 | BZT-R32 keeps the residual where the ring interface loses it | 15 `(n,k)` pairs | PASS |
| M13 | monotone key | 10 points across `[0,1]` | PASS (ordered variant) |

9 PASS · 3 CONDITIONAL · 1 FAIL.

## 4. Edge cases (§2 of the master prompt)

| Case | Behaviour | Where |
|---|---|---|
| negative values | ring: `n` negative, `f ∈ [0,1)` — verified (M1) | `bzt3/ring.py` |
| `-0.0` | encodes as 0; sign lost — documented | M1 |
| zero | BZT-R32 → 0; ring → `(0,0,0,0)` | tests |
| very large | ring needs `\|n\| < 2^24` for the 49-bit claim (M7) | M7 |
| NaN | BZT-FL: bit-exact (payload preserved); ring: raises (M6); takum: NaR | M6, tests |
| ±Inf | BZT-FL: bit-exact; BZT-R32: rejected (domain `[0,1]`); takum: `ll` overflow → max code | tests |
| subnormals | BZT-R32: `d < 2^-126` becomes subnormal, bound becomes absolute `2^-150` | T1 caveat |
| overflow/underflow | takum: `\|ℓ\| ≥ 255` saturates to max code / NaR | `bztx/formats.py` |
| rounding | RNE everywhere; tie-to-even checked on carry propagation (takum carries into the characteristic) | tests |

## 5. Complexity

| Operation | Cost |
|---|---|
| BZT-R32 encode | 1 compare, 1 subtract (or copy), 1 cast to f32, 1 shift-or — O(1) per value |
| BZT-R32 decode | 1 shift, 1 mask, 1 reinterpret, 1 subtract — O(1) per value |
| BZT-FL lossless encode | O(n), branch per value, ≥ 1 byte per value |
| BZT-FY lossy | O(n) + two passes per block (min/max) |
| ring encode | O(1) amortised, ≤ 15 iterations of the ring search |
| takum encode | O(1), ≤ 8 regime probes + ≤ 4 carry retries |

## 6. Threshold table

Measured with a 220-point log sweep (`d` from 0.5 down to 1e-17), median over 7 neighbouring
points. See whitepaper §4. BZT-R32 and float64 agree; posit32/takum32 hit 1 % at `7.7e-8`;
float32 at `2.1e-6`.

## 7. What is not proven here

* No bound is proven for BZT-FY's *rate* (only its error bound is proven: `(hi−lo)·2^-25`).
* No bound is proven for the mixed-radix packing (that would need an rANS-style redundancy
  argument; the literature value is `< log2(1 + 1/K)` for window `K`, arXiv:2612.05965).
* No claim is made about arithmetic (add/mul) in BZT-R32: only storage is analysed.

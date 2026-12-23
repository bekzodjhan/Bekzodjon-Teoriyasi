# BZT-GNS v0.1 — Geometric Network Number System

Experimental prototype: arbitrary-precision **base-12** numerals, written as a network of
place-nodes. **Status: research prototype, no performance or novelty claim.**

## Design decisions

- **Base 12.** Twelve digits `0..11`, each with a name and a 4-character token
  (`{00}` … `{11}`): Null, Aru, Beka, Cira, Doru, Esha, Faro, Gelu, Hira, Ivo, Jora, Kelu.
- **Place layout is a directed path.** Node `p0` is the most significant displayed digit, and
  its `place` field gives its power index (`12^k`). Edges link adjacent place indices
  (`p0 → p1 → …`) with `kind: "place-order"`.
- **Visual cross-links do not change the value.** Only the canonical path is encoded, so the
  network is a drawing of a positional numeral, not a new arithmetic.

## What it is not

- Not a compression method: `{NN}` tokens are longer than the digits they represent.
- Not a new numeral system in the mathematical sense: base-12 positional notation is standard.
- Not faster arithmetic: every operation is implemented with ordinary big-integer algorithms
  over a list of digits.

## Prior art to compare against

Radix-12 positional notation; Kaktovik numerals (a real, in-use base-20 system with a visual
alphabet); balanced ternary; and any standard arbitrary-precision library (`int` in Python,
GMP). A serious evaluation must show what the network representation adds over these — at the
moment, the honest answer is *a readable visual layout*, nothing more.

## Usage

```bash
python3 bzt_gns.py test                        # boundary cases + 500 property tests
python3 bzt_gns.py encode 2026                 # 2026 -> BZT tokens
python3 bzt_gns.py decode '{01}{00}{08}{02}'   # tokens -> integer
python3 bzt_gns.py add '{01}{00}' '{00}{02}'   # arithmetic on BZT strings
python3 bzt_gns.py network '{01}{00}{08}' --out network.json
```

`test` covers `0`, `11`, `12`, `143`, `144`, `10⁹⁹`, `10³⁰⁰` and `2²⁰⁴⁸`, then 500 random
property tests for add/subtract/multiply/divide, including the round-trip `decode(encode(n)) = n`.

## Limits

- Non-negative integers only in v0.1 (no sign, no fractions).
- Division is long division with repeated subtraction — correct, but not fast.
- The network JSON is a description of a numeral, not a serialisation format for storage.

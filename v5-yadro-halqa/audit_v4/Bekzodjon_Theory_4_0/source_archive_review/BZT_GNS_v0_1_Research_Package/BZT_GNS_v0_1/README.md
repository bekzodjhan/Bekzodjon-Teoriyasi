# BZT-GNS v0.1 — Geometric Network Number System

## Design decisions
- Geometry: hybrid glyph alphabet (12 distinct proposed geometric marks).
- Place layout: directed network path; node p0 is the most-significant displayed digit, while its `place` field gives its power index.
- Numeric basis: radix 12 with unbounded finite precision (arbitrary-length digit sequences).
- Supported values: all non-negative integers representable by finite memory; no fixed upper bound in the specification.

## Formal value
For digits d_i in {0,...,11}, least-significant first:
  N = Σ(i=0..m-1) d_i × 12^i.
Every finite non-negative integer has one unique canonical expansion when leading zero digits are prohibited.

## Why the network is not ambiguous
A graph with arbitrary branches alone does not define place values. v0.1 therefore uses a canonical directed path with ordered place indices. Additional edges may be added for visualization, but cannot alter numeric meaning unless a future version formally defines their semantics.

## Arithmetic
Addition: digitwise sum and carry in radix 12.
Subtraction: digitwise difference and borrow (v0.1 requires left >= right).
Multiplication: grade-school digit convolution and carries.
Division: long division in radix 12, returning quotient and remainder.
The code operates on digit arrays; Python integers are used only in test assertions and output conversion.

## Important limits
- Radix 12 is known, as are positional notation and carry arithmetic. This is not a claim of a new mathematical foundation.
- The 12 glyph sketches are proposed designs. No claim is made that they are globally unique or legally protectable.
- A graph-shaped display is a representation layer; it does not automatically improve compression or speed.
- Negative numbers, fractions, real numbers, complex numbers, error correction, and binary serialization are future specifications.
- No performance advantage or HPC validation has been established.

## Run
  python bzt_gns.py test
  python bzt_gns.py encode 12345678901234567890
  python bzt_gns.py decode '{01}{02}{03}'
  python bzt_gns.py add '<BZT-left>' '<BZT-right>'
  python bzt_gns.py network '<BZT-number>' --out network.json

The textual tokens {00}..{11} stand in for the visual glyphs in the SVG chart.

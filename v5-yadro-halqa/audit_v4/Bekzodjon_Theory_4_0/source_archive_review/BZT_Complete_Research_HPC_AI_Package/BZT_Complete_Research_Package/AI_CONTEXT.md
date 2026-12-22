# AI HANDOFF — Bekzodjon Theory (BZT) Research Package

You are receiving a complete draft research package for an experimental idea named **Bekzodjon Theory (BZT)**. Read this file and all files under `docs/` and `src/` before making claims.

## One-paragraph summary

BZT is a proposed framework for representing numeric and structured data compactly and potentially improving storage and computation. Its current concrete demonstrator, BZT-30, maps an integer `N` in the inclusive range `[10,000,000,000, 10,999,999,999]` to an offset `k = N - 10,000,000,000`, then stores `k` in exactly 30 bits because `0 <= k <= 999,999,999 < 2^30`. A 5×6 grid can visualize the 30 bits, but is not itself a compression method. The project explores exact/lossless and approximate/lossy modes, but only the exact BZT-30 packing demonstrator is implemented here. No claim of novel compression, 10× speed, 1000× compression, energy savings, or superiority has been established.

## Current status — do not overstate

- This is a research hypothesis and prototype, not a validated theory.
- The 30-bit width is mathematically sufficient for the stated range.
- For values constrained to that range, 30-bit packing saves 6.25% versus a 32-bit-per-value container at the payload level (`30/32 = 0.9375`), before metadata, alignment, indexing, and implementation overhead.
- A prior short Python smoke test found Python-level packing slower than a simple UINT32 baseline; that is not evidence about optimized native code or GPUs.
- No external supercomputer has been accessed and no HPC run has been completed.
- The user is an independent developer and has a Goethe University CSC support ticket: `Ticket#2026122110000022`. Do not imply access has been granted.

## What you must do

1. Audit the mathematical definitions and source code for correctness.
2. Identify exactly what is standard (bit packing, offset/bias encoding, quantization) versus any potentially novel contribution.
3. Propose fair baselines: UINT32, established 30-bit integer packing, and optionally Zstandard/LZ4 for byte streams. For lossy mode, compare with standard scalar quantization methods.
4. Review whether the benchmark measures equivalent work, includes metadata/padding, avoids undefined behavior, and validates exact round-trip.
5. Suggest a publication-quality experimental design, including datasets, hardware metadata, warmups, repeated trials, medians/spread, memory, throughput, and correctness.
6. If proposing a new algorithm, give a precise encoding/decoding specification and prove its invariants before coding.
7. Do not invent benchmark results, citations, hardware access, patentability, novelty, or performance claims.
8. Clearly label every result as theoretical, locally measured, or HPC measured.

## Questions that remain open

- What is the actual novel mathematical operation or data structure beyond range-offset encoding and bit packing?
- Can geometry provide a computational advantage beyond visualization?
- Which workload benefits: storage, random access, sequential scans, SIMD, GPU, database indexing, AI tensor representation?
- What are the exact trade-offs among compression ratio, decode speed, random access, and memory bandwidth?
- Is there a rigorous generalization beyond a known fixed numeric range?

## Deliverables expected from your review

Return:
- a concise technical assessment;
- bugs or risks found in code;
- a list of claims that are proven vs unproven;
- a fair baseline matrix;
- a revised experiment plan;
- concrete next steps ranked by priority;
- any code changes as complete files, not fragments.

## Communication style

Be rigorous and constructive. Do not flatter the inventor or dismiss the concept prematurely. Explain standard techniques plainly. The objective is independent validation, not confirmation bias.

BEKZODJON THEORY — BZT-HPC INDEPENDENT RESEARCH PACK

Purpose:
A reproducible first-stage benchmark package for an independent developer.
It does NOT prove BZT is faster or better. It tests a narrow exact-integer encoding
range and compares storage/encode/decode against conventional baselines.

Files:
- bzt_hpc.cpp: C++17 + OpenMP benchmark
- run_slurm.sh: example SLURM job script for a cluster (edit resources first)
- bzt_research_protocol.md: experimental protocol and reporting checklist

Recommended independent-developer path:
1. Run the benchmark on your own computer first.
2. Publish source, compiler flags, machine details, and raw results.
3. Ask a university researcher to review the design and, if appropriate, sponsor HPC access.
4. Only then request large HPC allocation. Many academic HPC allocations require an eligible
   institution or an academic project lead; access is not guaranteed to unaffiliated individuals.

Important scientific comparison:
A fair test must compare BZT-30 not only with UINT32 but also with an established 30-bit
integer-packing implementation. The 30-bit width is enabled by the known value range; it is
not by itself a new compression algorithm.

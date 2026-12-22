# BZT-HPC research protocol (independent developer)

## Research question
For integers in [10,000,000,000, 10,999,999,999], does the proposed BZT-30 representation
provide measurable benefits over conventional 32-bit storage and established 30-bit packing?

## Baselines
1. UINT32 fixed-width offsets.
2. A reputable established 30-bit bit-packing implementation (or a clearly documented
   reference implementation).
3. BZT-30 chunked packing.
4. Optional: Zstandard on the raw input bytes, with settings reported.

## Workloads
- Uniform random values across the full allowed range.
- Sequential values.
- Repeated values / low-cardinality values.
- Clustered values (local ranges).
- Sparse / structured arrays.
Do not report one workload as representative of all data.

## Metrics
- Total bytes including headers, chunk padding, indexes and metadata.
- Encode throughput (values/s and GB/s).
- Decode throughput.
- End-to-end time including I/O for a separate application-level test.
- Peak resident memory.
- CPU model, core count, RAM, compiler, compiler flags, thread pinning.
- Exact round-trip correctness.
- For approximate mode: max absolute error, RMSE, and task-level quality.

## Controls
- Same input, same machine, same compiler, same thread count.
- Warm-up runs and at least 5 measured repetitions.
- Report median and spread, not just best run.
- Separate allocation, input generation, I/O and compute timings.
- Do not compare Python baseline against native C++ BZT.

## Decision criteria
A BZT performance claim requires repeatable improvement against the strongest relevant baseline.
A 10x claim requires at least 10x on a clearly named metric and workload, with correctness/quality
maintained. Memory reduction must include all metadata and padding.

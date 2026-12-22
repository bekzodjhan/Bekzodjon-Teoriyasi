# BZT-HPC benchmark package

## What it tests
- UINT32 baseline: 32-bit fixed-width storage of the offset.
- BZT-30: 30-bit packed offset stream, encoded/decoded in independent chunks.
- OpenMP parallel execution on one multi-core node.
- Exact round-trip correctness and encoded byte count.

## Important limits
This is a benchmark prototype, not proof that BZT is a new or universally faster compression method.
The BZT representation exploits the known one-billion-value range. A standard 30-bit integer packer
is an established baseline that should also be included in a serious paper.
Chunk padding and metadata are relevant; reported byte counts include per-chunk byte padding but
not a future file header/index. The benchmark measures CPU packing loops, not full application speed.

## Compile locally
g++ -O3 -march=native -fopenmp -std=c++17 bzt_hpc.cpp -o bzt_hpc
./bzt_hpc 10000000 8 1048576

Arguments: item_count thread_count chunk_items

## Run on a SLURM cluster
1. Copy the package to your cluster.
2. Check the cluster's allowed CPU and memory limits.
3. Edit `#SBATCH --cpus-per-task` and `--mem` to match your allocation.
4. Submit: `sbatch run_slurm.sh`
5. Read the output file `bzt-hpc-JOBID.out`.

Do not request 1 billion items unless the node has enough RAM. The input vector alone needs about
4 GB, and the decoded vector adds another ~4 GB; temporary packed data and runtime overhead need more.
A 64 GB node is a safer starting point, but local cluster policies vary.

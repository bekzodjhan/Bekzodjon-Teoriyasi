#!/bin/bash
#SBATCH --job-name=bzt-hpc
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --time=01:00:00
#SBATCH --mem=64G
#SBATCH --output=bzt-hpc-%j.out

set -euo pipefail

# Load a compiler module if your cluster requires it, for example:
# module load gcc

g++ -O3 -march=native -fopenmp -std=c++17 bzt_hpc.cpp -o bzt_hpc

export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-32}"
export OMP_PROC_BIND=close
export OMP_PLACES=cores

echo "=== 10 million ==="
./bzt_hpc 10000000 "$OMP_NUM_THREADS" 1048576

echo "=== 100 million ==="
./bzt_hpc 100000000 "$OMP_NUM_THREADS" 1048576

echo "=== 1 billion ==="
./bzt_hpc 1000000000 "$OMP_NUM_THREADS" 1048576

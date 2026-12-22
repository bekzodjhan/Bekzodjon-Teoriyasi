#!/usr/bin/env bash
#SBATCH --job-name=bzt30
#SBATCH --output=bzt30-%j.out
#SBATCH --error=bzt30-%j.err
#SBATCH --time=01:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=64G

set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"

# Adapt partition/account/memory/time to the cluster's rules.
# Start with 10M. 100M and 1B may require substantially more memory.
module purge || true
module load GCC || true

g++ -O3 -std=c++17 -fopenmp src/bzt_hpc.cpp -o bzt_hpc
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-32}"
export OMP_PROC_BIND=close
export OMP_PLACES=cores

for n in 10000000 100000000; do
  echo "===== N=$n ====="
  ./bzt_hpc "$n" 7
done

# Uncomment only after confirming memory limits with cluster support:
# ./bzt_hpc 1000000000 5

#!/usr/bin/env bash
#SBATCH --job-name=bzt30
#SBATCH --array=0-14
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=64G
#SBATCH --output=results/slurm-%A_%a.out
#SBATCH --error=results/slurm-%A_%a.err
#
# 15 array tasks = 5 datasets x 3 sizes. Adjust partition/account to your
# cluster before submitting:
#     sbatch --partition=<name> --account=<acct> scripts/run_slurm.sh
# After all tasks finish:
#     python3 analyze.py results/*.csv --out results/summary.md

set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
mkdir -p build results

module purge || true
module load GCC || true

DATASETS=(uniform sequential clustered lowcard sparse)
NS=(10000000 100000000 1000000000)
TASK="${SLURM_ARRAY_TASK_ID:-0}"
DATASET="${DATASETS[$((TASK % 5))]}"
N="${NS[$((TASK / 5))]}"
THREADS="${SLURM_CPUS_PER_TASK:-32}"

g++ -O3 -march=native -std=c++17 -fopenmp bzt_hpc.cpp -o build/bzt_hpc

export OMP_NUM_THREADS="$THREADS"
export OMP_PROC_BIND=close
export OMP_PLACES=cores

echo "dataset=$DATASET n=$N threads=$THREADS host=$(hostname) date=$(date -Is)"
/usr/bin/time -v ./build/bzt_hpc \
  --n "$N" --reps 10 --dataset "$DATASET" --threads "$THREADS" \
  --csv "results/${DATASET}_n${N}_t${THREADS}.csv" 2> "results/${DATASET}_n${N}_t${THREADS}.time"

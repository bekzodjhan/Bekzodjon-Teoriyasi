#!/usr/bin/env python3
"""Drive the exhaustive code-space verification of csrc/exhaustive over all 2^32 codes.

    python3 benchmarks/exhaustive.py            # ~2-4 min on 4 cores
    python3 benchmarks/exhaustive.py --stride 1 # also checks canonicality on every code
"""
import argparse
import concurrent.futures as cf
import csv
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
CSRC = HERE.parent / "csrc"
EXE = CSRC / "build" / "exhaustive"
OUT = HERE.parent / "results"
FIELDS = ["format", "shard", "shards", "stride", "codes", "canonical", "noncanonical",
          "checked_canonical", "below_double_resolution", "ring_zero", "body_in_zone",
          "reserved_body", "inf_payload", "nan_codes"]


def run(fmt: str, shard: int, shards: int, stride: int):
    out = subprocess.run([str(EXE), "--format", fmt, "--shard", str(shard), str(shards),
                          "--stride", str(stride)], capture_output=True, text=True, check=True)
    rows = list(csv.DictReader(out.stdout.splitlines()))
    if out.stderr:
        sys.stderr.write(out.stderr)
    return rows[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stride", type=int, default=61)
    ap.add_argument("--shards", type=int, default=4)
    ap.add_argument("--formats", default="a21,a21_fix,a22,a23")
    ap.add_argument("--out", default=str(OUT / "exhaustive.csv"))
    args = ap.parse_args()
    if not EXE.exists():
        sys.exit("build first: make -C csrc")
    fmts = args.formats.split(",")
    jobs = [(f, s, args.shards, args.stride) for f in fmts for s in range(args.shards)]
    rows = []
    with cf.ThreadPoolExecutor(max_workers=min(len(jobs), 4)) as ex:
        for r in ex.map(lambda j: run(*j), jobs):
            rows.append(r)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{"format":10s} {"codes":>12s} {"canonical":>13s} {"checked":>13s} "
          f"{"ring_zero":>11s} {"body_in_zone":>12s}")
    for f in fmts:
        rs = [r for r in rows if r["format"] == f]
        tot = {k: sum(int(r[k]) for r in rs) for k in
               ("codes", "canonical", "noncanonical", "checked_canonical",
                "below_double_resolution", "ring_zero", "body_in_zone", "reserved_body",
                "inf_payload", "nan_codes")}
        assert tot["codes"] == 2 ** 32, tot
        print(f"{f:10s} {tot['codes']:12d} {tot['canonical']:13d} "
              f"{tot['checked_canonical']:13d} {tot['ring_zero']:11d} {tot['body_in_zone']:12d}"
              f"  below_double={tot['below_double_resolution']}")
        assert tot["noncanonical"] == 0, (f, tot)
    print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()

"""analyze.py — aggregate BZT-30 benchmark CSV files into a markdown report.

Usage:
    python3 analyze.py results/*.csv
    python3 analyze.py results/*.csv --out results/summary.md
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import defaultdict

FIELDS = ("dataset", "method", "threads", "n", "payload_bytes", "total_bytes",
          "enc_med_s", "dec_med_s", "enc_Mvals_s", "dec_Mvals_s", "peak_rss_mb", "exact")


def load(paths):
    rows = []
    for path in paths:
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            missing = set(FIELDS) - set(reader.fieldnames or ())
            if missing:
                sys.exit(f"{path}: missing columns {sorted(missing)}")
            for row in reader:
                rows.append({k: row[k] for k in FIELDS})
    return rows


def fnum(row, key):
    try:
        return float(row[key])
    except (TypeError, ValueError):
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    rows = load(args.csv)
    if not rows:
        sys.exit("no rows")

    by_dataset = defaultdict(list)
    for row in rows:
        by_dataset[row["dataset"]].append(row)

    lines = []
    lines.append("# BZT-30 benchmark summary\n")
    lines.append(f"Runs: {len(rows)} rows from {len(args.csv)} CSV file(s).\n")
    lines.append("| Dataset | Method | Threads | Bytes/value | Total/value | "
                 "vs uint32 | Encode Mval/s | Decode Mval/s | Peak RSS MB | Exact |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---|")

    for dataset in sorted(by_dataset):
        group = by_dataset[dataset]
        base = next((r for r in group if r["method"] == "uint32_memcpy"), None)
        base_payload = fnum(base, "payload_bytes") if base else 0.0
        for row in sorted(group, key=lambda r: (fnum(r, "payload_bytes"), r["method"])):
            n = max(1.0, fnum(row, "n"))
            payload = fnum(row, "payload_bytes")
            total = fnum(row, "total_bytes")
            ratio = (base_payload / payload) if payload and base_payload else 1.0
            lines.append(
                f"| {dataset} | {row['method']} | {row['threads']} | "
                f"{payload / n:.3f} | {total / n:.3f} | {ratio:.3f}x | "
                f"{fnum(row, 'enc_Mvals_s'):.1f} | {fnum(row, 'dec_Mvals_s'):.1f} | "
                f"{fnum(row, 'peak_rss_mb'):.1f} | {row['exact']} |"
            )

    # Per-dataset winners.
    lines.append("\n## Winners per dataset\n")
    lines.append("| Dataset | Smallest payload | Fastest encode | Fastest decode |")
    lines.append("|---|---|---|---|")
    for dataset in sorted(by_dataset):
        group = by_dataset[dataset]
        small = min(group, key=lambda r: fnum(r, "payload_bytes"))
        fast_enc = max(group, key=lambda r: fnum(r, "enc_Mvals_s"))
        fast_dec = max(group, key=lambda r: fnum(r, "dec_Mvals_s"))
        lines.append(
            f"| {dataset} | {small['method']} ({fnum(small, 'payload_bytes') / max(1.0, fnum(small, 'n')):.2f} B) | "
            f"{fast_enc['method']} ({fnum(fast_enc, 'enc_Mvals_s'):.0f} M/s) | "
            f"{fast_dec['method']} ({fnum(fast_dec, 'dec_Mvals_s'):.0f} M/s) |"
        )

    # Correctness gate.
    bad = [r for r in rows if r["exact"] != "yes"]
    lines.append("\n## Correctness\n")
    lines.append("All runs exact: **yes**" if not bad
                 else f"FAILED runs: {len(bad)} — " +
                      ", ".join(f"{r['dataset']}/{r['method']}" for r in bad))

    # Speed spread across repeated runs of the same cell.
    cells = defaultdict(list)
    for row in rows:
        cells[(row["dataset"], row["method"], row["threads"])].append(fnum(row, "enc_Mvals_s"))
    spread = [(k, statistics.pstdev(v) / statistics.mean(v))
              for k, v in cells.items() if len(v) > 1 and statistics.mean(v) > 0]
    if spread:
        worst = max(spread, key=lambda kv: kv[1])
        lines.append(f"\nLargest encode-rate spread across repeated CSVs: "
                     f"{worst[0][0]}/{worst[0][1]} ({worst[1] * 100:.1f}% CV).")

    text = "\n".join(lines) + "\n"
    print(text)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text)


if __name__ == "__main__":
    main()

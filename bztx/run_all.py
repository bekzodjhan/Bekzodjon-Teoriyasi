#!/usr/bin/env python3
"""Run every BZT-X experiment in order and write one summary.

    python3 -m bztx.run_all --quick     # audit + math + thresholds + security
    python3 -m bztx.run_all             # everything incl. compression and memory

Nothing is written to results/ unless --write is passed: summary.json records machine
timings and audit.json counts files, so both go stale on any change and would dirty the
tree on every CI run.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

OUT = pathlib.Path(__file__).resolve().parent / "results"


def _run(module, extra=()):
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, "-m", module, *extra], capture_output=True, text=True)
    return {"module": module, "rc": r.returncode,
            "sec": round(time.perf_counter() - t0, 1),
            "tail": (r.stdout or r.stderr).strip().splitlines()[-3:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-slow", action="store_true")
    ap.add_argument("--write", action="store_true",
                    help="also refresh results/summary.json (it records machine timings)")
    a = ap.parse_args()
    # audit.json is a census of the tree, not a measurement: running it in CI would
    # rewrite the committed file on every code change. It is refreshed by hand.
    mods = [("bztx.audit", ("--no-write",)), "bztx.mathcheck", "bztx.thresholds",
            "bztx.countertests", "bztx.security", "bztx.rejected"]
    if not a.quick:
        mods += ["bztx.compression", "bztx.vector", "bztx.memory", "bztx.adaptive",
                 "bztx.orbital"]
    if not a.quick and not a.no_slow:
        mods += ["bztx.rate_distortion", "bztx.realdat", "bztx.block_search",
                 "bztx.orbital_rd", "bztx.mission", "bztx.bitacct", "bztx.bitplanes",
                 "bztx.backends",
                 "bztx.native", ("bztx.native", ("--wrappers",)),
                 # The published tables read these files, so they must be written here:
                 # a results file with no producer in this list is a number no diff will catch.
                 ("bztx.container", ("bench",)), "bztx.backend_envelope",
                 "bztx.orbital_long", "bztx.omni_long", "bztx.multi_channel",
                 "bztx.rivals"]
    runs = []
    for m in mods:
        runs.append(_run(*m) if isinstance(m, tuple) else _run(m))
    files = sorted(p.name for p in OUT.glob("*.json"))
    summary = {"quick": a.quick, "runs": runs, "result_files": files}
    if a.write:
        (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    for r in runs:
        print(f"{r['module']:<22} rc={r['rc']} {r['sec']:>6.1f}s")
    bad = [r for r in runs if r["rc"] != 0]
    if bad:
        raise SystemExit(f"failed modules: {[b['module'] for b in bad]}")


if __name__ == "__main__":
    main()

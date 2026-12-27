#!/usr/bin/env python3
"""P0 — repository inventory and component audit.

Walks the repository, counts what is there, hashes the codecs that the theory
rests on, and joins the inventory with the measured verdicts from the other
bztx modules. The component table is written as JSON so the report and the
README are generated from the same numbers.

    python3 -m bztx.audit               # -> bztx/results/audit.json
    python3 -m bztx.audit --no-write    # print only; the file is a census, not a measurement

`audit.json` counts files and lines, so it goes stale the moment anything is added.
CI runs the module with `--no-write` and the file is refreshed deliberately.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent / "results"
SKIP = {".git", "__pycache__", ".pytest_cache", "node_modules", "bztx/results"}

CODE_EXT = {".py": "Python", ".c": "C", ".h": "C header", ".cpp": "C++", ".cu": "CUDA",
            ".rs": "Rust", ".js": "JavaScript", ".kt": "Kotlin", ".java": "Java",
            ".sh": "Shell", ".md": "Markdown", ".tex": "LaTeX", ".yml": "CI/YAML"}
KEY_FILES = ["codecs/bztl.py", "codecs/bzt30.py", "codecs/bzt_roundtrip.py",
             "v2-yadro-halqa/bzt3/ring.py", "v2-yadro-halqa/bzt2/band.py",
             "bench/formats.py", "bztx/formats.py", "bztx/bzt_float.py"]


def inventory():
    counts, loc, files = {}, {}, []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        skipped = any(part in SKIP or part.startswith(".git") for part in p.parts)
        if skipped or "/bztx/results" in rel:
            continue
        ext = p.suffix.lower()
        kind = CODE_EXT.get(ext)
        if not kind:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        lines = text.count("\n") + 1
        counts[kind] = counts.get(kind, 0) + 1
        loc[kind] = loc.get(kind, 0) + lines
        files.append({"path": rel, "kind": kind, "lines": lines,
                      "sha256": hashlib.sha256(text.encode("utf-8", "ignore")).hexdigest()[:16]})
    return counts, loc, files


def test_inventory(files):
    tests = [f for f in files if "test" in pathlib.Path(f["path"]).name]
    n_funcs = 0
    for f in tests:
        txt = (ROOT / f["path"]).read_text(encoding="utf-8", errors="ignore")
        n_funcs += len(re.findall(r"^\s*(?:async )?def test_\w+", txt, re.M))
        n_funcs += len(re.findall(r"^\s*(?:it|test)\(", txt, re.M))
    return {"test_files": len(tests), "test_functions": n_funcs,
            "paths": [f["path"] for f in tests]}


def hashes():
    out = {}
    for rel in KEY_FILES:
        p = ROOT / rel
        if p.exists():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    return out


def load(name):
    p = OUT / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def components():
    """Component table joined with measured verdicts."""
    math = load("mathcheck.json") or []
    verdicts = {r["id"]: r["verdict"] for r in math}
    sec = load("security.json") or {}
    fuzz = (sec.get("summary") or {})
    return [
        {"component": "BZT-L (codecs/bztl.py)", "math": "1-x in 53-bit integer, [0.5,1)",
         "code": "present", "test": f"M9/M10 {verdicts.get('M10', '?')}",
         "gap": "domain is a single binade; no NaN/Inf contract", "severity": "Low"},
        {"component": "BZT-30 (codecs/bzt30.py)", "math": "30-bit pack of [1e10,11e9)",
         "code": "present", "test": f"M9 {verdicts.get('M9', '?')}",
         "gap": "domain is one decade; sign/zero handled by rejection", "severity": "Low"},
        {"component": "BZT-R (v2-yadro-halqa/bzt3)", "math": "nucleus + ring k, 10^-k step",
         "code": "present", "test": f"M1-M8 {verdicts.get('M1', '?')}/{verdicts.get('M6', '?')}",
         "gap": "no NaN/Inf path (M6 FAIL); ring bound unreachable for |n|>1 (M4); "
                "nucleus width not in the bit count (M7)",
         "severity": "High"},
        {"component": "BZT-R32 (bench/formats.py)", "math": "1 hull bit + binary32 of d",
         "code": "present",
         "test": f"M11/M12 {verdicts.get('M11', '?')}/{verdicts.get('M12', '?')}",
         "gap": "domain [0,1] only; needs a block range outside it", "severity": "Medium"},
        {"component": "BZT-Float (bztx/bzt_float.py)", "math": "Gorilla XOR / block range + hull",
         "code": "present",
         "test": (f"fuzz {fuzz.get('lossless', {}).get('mutated', {}).get('accepted', '?')}"
                  f" accepted of {fuzz.get('lossless', {}).get('mutated', {}).get('n', '?')}"),
         "gap": "lossy rate is fixed at ~2x; no variable-rate knob", "severity": "Medium"},
        {"component": "takum (bztx/formats.py)", "math": "Hunhold 2408.10594 Def. 1-2",
         "code": "present", "test": "roundtrip 2^-23 / 2^-48, monotone",
         "gap": "scalar reference only; no arithmetic (add/mul)", "severity": "Medium"},
        {"component": "HPC/GPU/kvant modules", "math": "conceptual in the v2 book",
         "code": "partial" if (ROOT / "hpc").exists() else "absent", "test": "not run here",
         "gap": "no CUDA build, no MPI run, no quantum device", "severity": "Bloqed"},
    ]


def run(write: bool = True):
    counts, loc, files = inventory()
    res = {"files_by_kind": counts, "lines_by_kind": loc,
           "total_files": len(files), "total_lines": sum(loc.values()),
           "tests": test_inventory(files), "key_hashes": hashes(),
           "components": components(),
           "largest": sorted(files, key=lambda f: -f["lines"])[:10]}
    if write:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "audit.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"files: {len(files)}, lines: {sum(loc.values())}")
    for k in sorted(counts):
        print(f"  {k:<12} {counts[k]:>4} files {loc[k]:>7} lines")
    print("tests:", res["tests"]["test_files"], "files,",
          res["tests"]["test_functions"], "functions")
    return res


if __name__ == "__main__":
    import sys
    run(write="--no-write" not in sys.argv[1:])

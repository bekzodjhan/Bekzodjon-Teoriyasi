"""Render the published tables straight from `results/*.json`.

Every number in `bztx/README.md`, `docs/en/BZT_X_FULL.md` and
`docs/en/BZT_X_WHITEPAPER.md` is copied by hand today, and that is how the 1e-05 row of
the envelope kept two contradictory versions for a release. The tables now live between

    <!-- table:envelope begin -->
    ...
    <!-- table:envelope end -->

markers and are rewritten from the JSON:

    python3 -m bztx.render_tables           # rewrite the blocks
    python3 -m bztx.render_tables --check   # fail when a block is stale (used by tests)
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS = pathlib.Path(__file__).resolve().parent / "results"

DOCS = (
    ROOT / "bztx" / "README.md",
    ROOT / "bztx" / "README.uz.md",
    ROOT / "docs" / "en" / "BZT_X_FULL.md",
    ROOT / "docs" / "en" / "BZT_X_WHITEPAPER.md",
)

BACKEND = "lzma6"          # the backend behind every published ratio


def _tol(tol: str) -> str:
    return {"1e-02": "1 %", "1e-03": "0.1 %", "1e-04": "0.01 %",
            "1e-05": "10⁻⁵", "1e-06": "10⁻⁶", "1e-07": "10⁻⁷"}.get(tol, tol)


def _load(name: str) -> dict:
    path = RESULTS / name
    if not path.exists():
        raise SystemExit(f"missing {path}: run the experiment that writes it first")
    return json.loads(path.read_text(encoding="utf-8"))


def table_envelope() -> str:
    """30 channels, per-channel streams, published and symmetric protocol side by side."""
    be = _load("backend_envelope.json")["zfp_symmetric"][BACKEND]
    out = ["| Allowed error | BZT-2L | ZFP (raw) | published lead | ZFP + LZMA-6 | symmetric lead |",
           "|---|---|---|---|---|---|"]
    for tol in sorted(be, key=lambda t: -float(t)):
        v = be[tol]
        out.append(f"| {_tol(tol)} | **{v['bzt']:.2f}×** | {v['zfp_raw']:.2f}× | "
                   f"{v['lead_vs_raw_zfp']:.2f}× | {v['zfp']:.2f}× | **{v['lead']:.2f}×** |")
    return "\n".join(out)


def table_container() -> str:
    """The shipped container (`bztx/container.py`), each codec with the same backend."""
    co = _load("container.json")
    tols = ["1e-02", "1e-03", "1e-04"]
    out = ["| Object | " + " | ".join(f"{_tol(t)} BZT (ZFP)" for t in tols)
           + " | lead at 1 % / 0.1 % / 0.01 % |",
           "|---|" + "---|" * len(tols) + "---|"]
    for name, entry in co["targets"].items():
        cells, leads = [], []
        for t in tols:
            row = entry[t]
            best = max((k for k in row if k != "zfp_6xN_normalised"),
                       key=lambda k: row[k]["ratio"])
            zfp = row["zfp_6xN_normalised"]["ratio_post"][best]
            cells.append(f"{row[best]['ratio']:.2f} ({zfp:.2f})")
            leads.append(f"{row[best]['ratio'] / zfp:.2f}×")
        out.append(f"| {name} | " + " | ".join(cells) + " | " + " | ".join(leads) + " |")
    return "\n".join(out)


def table_object() -> str:
    """Per-channel versus one container per object, both codecs, same backend."""
    mc = _load("multi_channel.json")
    tols = sorted({t for per in mc.values() for t in per})
    out = ["| Object | " + " | ".join(f"{_tol(t)} per channel → one file" for t in tols) + " |",
           "|---|" + "---|" * len(tols)]
    for name, per in mc.items():
        cells = []
        for t in tols:
            v = per[t]
            cells.append(f"{v['bzt_sep']:.2f}× → {v['bzt_multi']:.2f}×")
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    return "\n".join(out)


TABLES = {"envelope": table_envelope,
          "container": table_container,
          "object": table_object}


def render(text: str) -> str:
    for name, fn in TABLES.items():
        begin = f"<!-- table:{name} begin -->"
        end = f"<!-- table:{name} end -->"
        if begin not in text:
            continue
        body = fn()
        head, rest = text.split(begin, 1)
        _, tail = rest.split(end, 1)
        text = f"{head}{begin}\n{body}\n{end}{tail}"
    return text


def run(check: bool = False) -> int:
    stale = []
    for path in DOCS:
        text = path.read_text(encoding="utf-8")
        new = render(text)
        if new == text:
            continue
        if check:
            stale.append(path.relative_to(ROOT))
        else:
            path.write_text(new, encoding="utf-8")
            print(f"  yozildi: {path.relative_to(ROOT)}")
    if check and stale:
        print("stale table blocks: " + ", ".join(map(str, stale)))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run("--check" in sys.argv))

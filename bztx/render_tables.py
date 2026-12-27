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
import statistics as st
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS = pathlib.Path(__file__).resolve().parent / "results"

DOCS = (
    ROOT / "bztx" / "README.md",
    ROOT / "bztx" / "README.uz.md",
    ROOT / "docs" / "en" / "BZT_X_FULL.md",
    ROOT / "docs" / "en" / "BZT_X_WHITEPAPER.md",
    ROOT / "docs" / "en" / "RIVALS.md",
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
    """30 channels, per-channel streams, published and symmetric protocol side by side.

    The last column is the pairwise one: a median of ratios is not a ratio of medians, and
    the win-rate with its sign test is the claim that survives a single bad channel.
    """
    be = _load("backend_envelope.json")["zfp_symmetric"][BACKEND]
    paired = _load("backend_envelope.json")["paired"][BACKEND]
    out = ["| Allowed error | BZT-2L | ZFP (raw) | published lead | ZFP + LZMA-6 "
           "| symmetric lead | per channel: wins, median (worst) |",
           "|---|---|---|---|---|---|---|"]
    for tol in sorted(be, key=lambda t: -float(t)):
        v, q = be[tol], paired[tol]
        out.append(f"| {_tol(tol)} | **{v['bzt']:.2f}×** | {v['zfp_raw']:.2f}× | "
                   f"{v['lead_vs_raw_zfp']:.2f}× | {v['zfp']:.2f}× | **{v['lead']:.2f}×** | "
                   f"{q['wins']}/{q['n']}, {q['median']:.2f}× ({q['worst']:.2f}×) |")
    return "\n".join(out)


def table_provenance() -> str:
    """Which module writes which result file, with the library versions behind it."""
    be = _load("backend_envelope.json")["provenance"]
    v = be["versions"]
    out = ["| Result file | Producer | Python | numpy | zfpy | brotli |",
           "|---|---|---|---|---|---|",
           f"| `backend_envelope.json` | `{be['producer']}` | {v['python']} | {v['numpy']} "
           f"| {v['zfpy']} | {v['brotli']} |"]
    for name, producer in (
        ("container.json", "python3 -m bztx.container bench"),
        ("multi_channel.json", "python3 -m bztx.multi_channel"),
        ("omni_long.json", "python3 -m bztx.omni_long"),
        ("orbital_long.json", "python3 -m bztx.orbital_long"),
    ):
        exists = (RESULTS / name).exists()
        out.append(f"| `{name}` | `{producer}` | {'ok' if exists else 'missing'} | | | |")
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


def table_rejected() -> str:
    """The rejected ideas, re-measured by `bztx/rejected.py` on a named anchor channel."""
    r = _load("rejected.json")
    a, w = r["anchor"], r["whole"]
    out = [f"Anchor: **{a['object']}.{a['channel']}**, n = {a['n']:,}, "
           f"relative tolerance {a['tol']:.0%}, LZMA-6 wrapper on every stream "
           f"(`python3 -m bztx.rejected`).",
           "",
           "| Variant | Ratio | vs chosen | Delivered error | Residual layer |",
           "|---|---|---|---|---|",
           f"| one block, searched (**chosen**: block {w['block']}, base {w['bits']} bits) "
           f"| **{w['ratio']:.2f}×** | — | {w['err'] * 100:.2f} % "
           f"| {'yes' if w['residual'] else 'no'} |"]
    for parts, v in r["segments"].items():
        out.append(f"| {parts} segments, each searched | {v['ratio']:.2f}× "
                   f"| {100 * (v['vs_whole'] - 1):+.0f} % | {v['err'] * 100:.2f} % | no |")
    for bits, v in r["eight_bit"].items():
        same = " (search refuses to waste bytes)" if int(bits) > w["bits"] else ""
        out.append(f"| base forced to {bits} bits | {v['ratio']:.2f}× "
                   f"| {100 * (v['ratio'] / w['ratio'] - 1):+.0f} % | {v['err'] * 100:.2f} % "
                   f"| {'yes' if v['residual'] else 'no'}{same} |")
    return "\n".join(out)


def _cell(bzt: float, raw: float | None, sym: float | None) -> str:
    """One tolerance, three numbers: the codec, the codec against raw ZFP, against wrapped."""
    if not sym:
        return f"**{bzt:.2f}×** ({raw:.2f}× raw)"
    return (f"**{bzt:.2f}×** vs {sym:.2f}× = "
            f"{'>' if bzt > sym else '<'}{max(bzt, sym) / min(bzt, sym):.2f}× "
            f"[raw {raw:.2f}×]")


def table_solar() -> str:
    """Ten years of OMNI2: BZT-2L against ZFP under the symmetric protocol."""
    om = _load("omni_long.json")
    tols = ["1e-02", "1e-03", "1e-04"]
    out = ["| Channel | Hours | " + " | ".join(f"{_tol(t)} BZT vs ZFP+LZMA" for t in tols)
           + " |",
           "|---|---|" + "---|" * len(tols)]
    for ch, entry in om["channels"].items():
        cells = []
        for t in tols:
            row = entry["rows"][t]
            cells.append(_cell(row["bzt2l"]["ratio"],
                               (row.get("zfp") or {}).get("ratio"),
                               (row.get("zfp_wrapped") or {}).get("ratio")))
        out.append(f"| `{ch}` | {entry['n']:,} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def table_long() -> str:
    """Parker / Moon / Voyager 1 over a year and a decade, same protocol."""
    ol = _load("orbital_long.json")
    tols = ["1e-02", "1e-04", "1e-06"]
    out = ["| Series | Points | Step | " + " | ".join(f"{_tol(t)} BZT vs ZFP+LZMA"
                                                       for t in tols) + " |",
           "|---|---|---|" + "---|" * len(tols)]
    for name, entry in ol["series"].items():
        step = entry["spec"]["step"]
        cells = []
        for t in tols:
            row = entry["rows"]["X"][t]
            cells.append(_cell(row["bzt2l"]["ratio"],
                               (row.get("zfp") or {}).get("ratio"),
                               (row.get("zfp_wrapped") or {}).get("ratio")))
        out.append(f"| {name.replace('_long', '').replace('1', ' 1')} | {entry['points']:,} "
                   f"| {step} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def table_rivals() -> str:
    """Codec vs codec at the same delivered error: BZT-2LP, SZ3 (wrapped), ZFP (wrapped)."""
    rv = _load("rivals.json")
    tols = ["1e-02", "1e-03", "1e-04", "1e-05"]
    cols = ["Channel"] + [c for t in tols for c in (f"{_tol(t)} BZT-2LP", f"{_tol(t)} SZ3",
                                                    "lead")]
    out = ["| " + " | ".join(cols) + " |", "|---|" + "---|" * (3 * len(tols))]
    flat = {}
    for obj, entry in rv["channels"].items():
        for ch, data in entry["channels"].items():
            flat[f"{obj}.{ch}"] = data
    for name, data in flat.items():
        cells = []
        for t in tols:
            row = data["rows"][t]
            ours = row["bzt2lp"]["ratio"]
            sz = (row.get("sz3") or {}).get("wrapped_ratio")
            if not sz:
                cells += [f"{ours:.1f}×", "—", "—"]
                continue
            lead = ours / sz
            mark = ">" if lead >= 1 else "<"
            cells += [f"{ours:.1f}×", f"{sz:.1f}×", f"{mark}{max(lead, 1 / lead):.2f}×"]
        out.append(f"| `{name}` | " + " | ".join(cells) + " |")
    return "\n".join(out)


def table_rival_summary() -> str:
    """Median over 30 channels plus the paired per-channel record against SZ3."""
    rv = _load("rivals.json")
    flat = {f"{o}.{c}": v for o, e in rv["channels"].items() for c, v in e["channels"].items()}
    out = ["| tol | BZT-2LP median | SZ3 median | BZT-2LP wins | median lead | worst cell |",
           "|---|---|---|---|---|---|"]
    for tol in ("1e-02", "1e-03", "1e-04", "1e-05", "1e-06"):
        rows = [v["rows"][tol] for v in flat.values() if tol in v["rows"]]
        ours = [r["bzt2lp"]["ratio"] for r in rows]
        sz = [(r.get("sz3") or {}).get("wrapped_ratio") for r in rows]
        pairs = [(a, b) for a, b in zip(ours, sz, strict=False) if b]
        if not pairs:
            continue
        leads = [a / b for a, b in pairs]
        wins = sum(1 for a, b in pairs if a > b)
        sz_median = st.median([b for _, b in pairs])
        out.append(f"| {_tol(tol)} | {st.median(ours):.1f}× | {sz_median:.1f}× "
                   f"| {wins}/{len(pairs)} | {st.median(leads):.2f}× | {min(leads):.2f}× |")
    return "\n".join(out)


def table_codec_choice() -> str:
    """The four codecs on the same 30 channels: what the predictive stage bought."""
    rv = _load("rivals.json")
    flat = {f"{o}.{c}": v for o, e in rv["channels"].items() for c, v in e["channels"].items()}
    out = ["| tol | BZT-2L (shipped) | BZT-2LP | SZ3 | BZT-2LP / BZT-2L | BZT-2LP wins vs SZ3 |",
           "|---|---|---|---|---|---|"]
    for tol in ("1e-02", "1e-03", "1e-04", "1e-05", "1e-06"):
        rows = [v["rows"][tol] for v in flat.values() if tol in v["rows"]]
        l2 = [r["bzt2l"]["ratio"] for r in rows]
        lp = [r["bzt2lp"]["ratio"] for r in rows]
        sz = [r["sz3"]["wrapped_ratio"] for r in rows if r.get("sz3")]
        wins = sum(1 for a, b in zip(lp, sz, strict=False) if a > b)
        out.append(f"| {_tol(tol)} | {st.median(l2):.1f}× | **{st.median(lp):.1f}×** "
                   f"| {st.median(sz):.1f}× | {st.median(lp) / st.median(l2):.2f}× "
                   f"| {wins}/{len(sz)} |")
    return "\n".join(out)


def table_solar_windows() -> str:
    """Is the ten-year ratio stable across the solar cycle, or an average of regimes?"""
    d = _load("omni_long.json")
    wins = list(d["windows"])
    out = ["| Channel | tol | " + " | ".join(wins) + " | spread |",
           "|---|---|" + "---|" * (len(wins) + 1)]
    for ch, entry in d["windows"][wins[0]].items():
        for tol in entry["rows"]:
            cells = [f"{d['windows'][w][ch]['rows'][tol]['bzt2l']['ratio']:.2f}×" for w in wins]
            sp = d["window_spread"][f"{ch}@{tol}"]["spread_pct"]
            out.append(f"| `{ch}` | {_tol(tol)} | " + " | ".join(cells) + f" | {sp:.1f} % |")
    return "\n".join(out)


TABLES = {"envelope": table_envelope,
          "container": table_container,
          "object": table_object,
          "provenance": table_provenance,
          "rejected": table_rejected,
          "solar": table_solar,
          "long": table_long,
          "rivals": table_rivals,
          "rival_summary": table_rival_summary,
          "codec_choice": table_codec_choice,
          "solar_windows": table_solar_windows}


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

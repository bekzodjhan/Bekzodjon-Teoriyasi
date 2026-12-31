"""Every published ratio carries its protocol, and the prose follows the JSON.

Three things are asserted here:

1. The tables in the README and the two reports are the rendered form of
   `results/*.json` — a number typed by hand fails the build.
2. ZFP is measured with the same entropy backend as BZT-2L. The published lead is
   allowed to be larger (it compares wrapped BZT against raw ZFP), but the symmetric
   lead must still exist and must be smaller.
3. Each results file has a module in the repository that writes it, so no table can
   come from a script that is gone.
"""
import json
import pathlib

import pytest

from bztx import render_tables

ROOT = pathlib.Path(__file__).resolve().parents[2]
RESULTS = ROOT / "bztx" / "results"


def _load(name):
    path = RESULTS / name
    if not path.exists():
        pytest.skip(f"{name} not generated yet: run the module that writes it")
    return json.loads(path.read_text(encoding="utf-8"))


def test_tables_are_rendered_from_json():
    assert render_tables.run(check=True) == 0, (
        "a table block is stale: run `python3 -m bztx.render_tables`")


def test_zfp_is_measured_with_the_same_backend():
    sym = _load("backend_envelope.json")["zfp_symmetric"]
    assert sym, "no symmetric section"
    for backend, per_tol in sym.items():
        for tol, row in per_tol.items():
            assert row["zfp"] > row["zfp_raw"], (
                f"{backend} {tol}: wrapping ZFP did not help, check the protocol")
            assert row["lead"] < row["lead_vs_raw_zfp"], (
                f"{backend} {tol}: symmetric lead must be below the raw-ZFP lead")
            assert row["lead"] > 1.0, f"{backend} {tol}: BZT-2L lost the symmetric test"


def test_published_lead_is_reproducible():
    """The 2.65x headline is BZT+LZMA over raw ZFP; it must come out of the JSON."""
    row = _load("backend_envelope.json")["zfp_symmetric"]["lzma6"]["1e-02"]
    assert row["lead_vs_raw_zfp"] == pytest.approx(2.65, abs=0.02)
    assert row["lead"] == pytest.approx(1.54, abs=0.02)


def test_container_reports_a_wrapped_zfp_column():
    co = _load("container.json")
    for name, entry in co["targets"].items():
        for tol in co["tolerances"]:
            zfp = entry[f"{tol:.0e}"]["zfp_6xN_normalised"]
            assert zfp["ratio_post"], f"{name}: ZFP has no post-compressed ratio"
            for backend, ratio in zfp["ratio_post"].items():
                assert ratio > zfp["ratio"], (
                    f"{name} {backend}: wrapping ZFP must beat raw ZFP")


def test_multi_channel_json_has_a_producer():
    mc = _load("multi_channel.json")
    assert (ROOT / "bztx" / "multi_channel.py").exists()
    for name, per in mc.items():
        for tol, row in per.items():
            assert row["bzt_multi"] > row["bzt_sep"], (
                f"{name} {tol}: one container should beat per-channel streams")
            assert row["zfp_2d_normalised"] > 0


# --------------------------------------------------------------- producers and drift

def test_every_results_file_has_a_producer_that_run_all_runs():
    """A results file nobody writes is a number no diff can catch (docs/GAPS.md G1)."""
    import re

    run_all = (ROOT / "bztx" / "run_all.py").read_text(encoding="utf-8")
    scheduled = set(re.findall(r'"bztx\.(\w+)"', run_all))
    assert "backend_envelope" in scheduled and "container" in scheduled

    # audit.json is a census of the tree (refreshed by hand) and summary.json only exists
    # with --write; both are documented exceptions, not silent ones.
    exempt = {"audit", "summary"}
    sources = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / "bztx").glob("*.py")}
    for path in sorted((ROOT / "bztx" / "results").glob("*.json")):
        stem = path.stem
        if stem in exempt:
            continue
        producers = [mod for mod, src in sources.items()
                     if f'{stem}.json' in src and "results" in src]
        assert producers, f"{stem}.json has no producer anywhere in bztx/"
        assert any(p in scheduled for p in producers), (
            f"{stem}.json is written by {producers}, none of which run_all schedules")


def test_translated_readmes_do_not_carry_numbers_without_markers():
    """16 translations times 6 numbers is how the 1e-05 row went stale twice (GAPS.md G7)."""
    import re

    # The envelope ratios are the ones that moved twice; a stable size ratio (2.53x for the
    # 13-digit grid) is not the risk this guards.
    numeric = re.compile(r"\b(2\.65|1\.86|1\.39|1\.32|1\.27|1\.18|1\.54|1\.30)")
    for path in sorted(ROOT.glob("README*.md")):
        text = path.read_text(encoding="utf-8")
        primary = {"README.md", "README.uz.md", "README.en.md"}   # maintained with bztx/README.md
        if "<!-- table:" in text or path.name in primary:
            continue
        assert not numeric.search(text), (
            f"{path.name} carries a hand-written ratio; link to the rendered table instead")


def test_backend_envelope_records_versions_and_spread():
    be = _load("backend_envelope.json")
    prov = be["provenance"]
    assert prov["versions"]["numpy"] and prov["versions"]["zfpy"]
    assert prov["backends_missing"] == [], "a missing backend silently drops a column"
    pair = be["paired"]["lzma6"]["1e-02"]
    assert pair["wins"] == pair["n"] == 30
    assert pair["sign_test_p"] < 1e-6
    assert pair["worst"] > 1.0, "30/30 and a worst channel above 1.0 is the claim"


def test_audit_spread_is_deterministic():
    """The 95 % band is order statistics, not a bootstrap: the repository forbids RNG."""
    import sys
    sys.path.insert(0, str(ROOT))
    from bztx.backend_envelope import _percentile, _spread

    vals = [1.0, 2.0, 3.0, 4.0, 5.0]
    assert _percentile(vals, 0.5) == 3.0
    assert _percentile(vals, 0.0) == 1.0 and _percentile(vals, 1.0) == 5.0
    s = _spread(vals)
    assert s["median"] == 3.0 and s["min"] == 1.0 and s["max"] == 5.0
    assert s["n"] == 5 and s["p10"] < s["median"] < s["p90"]


def test_long_series_carry_the_symmetric_zfp_column():
    """The 10-year tables used to bracket raw ZFP against wrapped BZT (GAPS.md G17)."""
    om = _load("omni_long.json")
    for ch, entry in om["channels"].items():
        for tol, row in entry["rows"].items():
            assert row["zfp_wrapped"], f"OMNI2 {ch} {tol}: no wrapped ZFP"
            assert row["bzt2l"]["ratio"] > 0
    ol = _load("orbital_long.json")
    for name, entry in ol["series"].items():
        for chan, rows in entry["rows"].items():
            for tol, row in rows.items():
                assert row["zfp_wrapped"], f"{name} {chan} {tol}: no wrapped ZFP"


def test_losses_are_published_not_hidden():
    """A cell where ZFP wins must stay in the JSON: deleting it would be the old sin."""
    om = _load("omni_long.json")
    losses = [(ch, tol) for ch, e in om["channels"].items() for tol, r in e["rows"].items()
              if r["zfp_wrapped"] and r["zfp_wrapped"]["ratio"] > r["bzt2l"]["ratio"]]
    assert ("V_sw", "1e-04") in losses, "the V_sw 0.01 % loss must stay on the record"


def test_encode_best_wrap_is_a_sizer_not_an_output_step():
    """`wrap` scores candidates; the returned stream is raw.

    Two published files (rejected.json, rivals.json) measured `len(blob)` while passing
    `wrap`, which understates every ratio by ~3x on smooth channels. This test pins the
    contract so a future caller cannot repeat it silently.
    """
    from bztx.orbital import load
    from bztx.twolayer import encode_best

    x = load("ISS")["X"]
    marker = lambda b: b + b"0123456789abcdef"     # noqa: E731 - a deliberate non-compressor
    blob, _ = encode_best(x, 1e-2, wrap=marker)
    assert b"0123456789abcdef" not in blob, "encode_best applied wrap to its output"
    import lzma

    assert len(lzma.compress(blob, preset=6)) * 2 < len(blob), \
        "the raw stream must be much larger than its wrapped form on this channel"

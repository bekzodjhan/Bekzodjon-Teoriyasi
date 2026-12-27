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

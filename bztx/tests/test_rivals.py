"""The rival register must stay a measurement, not a claim.

Two things are checked here and nothing else: the bound that every codec promises is the
bound it delivers, and the pairwise record in `docs/en/RIVALS.md` is computed from
`results/rivals.json` rather than typed into the prose.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from bztx import predictive

ROOT = pathlib.Path(__file__).resolve().parents[2]
RES = pathlib.Path(__file__).resolve().parents[1] / "results"


def _load(name: str) -> dict:
    return json.loads((RES / name).read_text(encoding="utf-8"))


def _rows() -> list[tuple[str, str, dict]]:
    rivals = _load("rivals.json")
    out = []
    for obj, entry in rivals["channels"].items():
        for ch, data in entry["channels"].items():
            for tol, row in data["rows"].items():
                out.append((f"{obj}.{ch}", tol, row))
    return out


def test_rivals_cover_every_envelope_object():
    rivals = _load("rivals.json")
    assert len(rivals["channels"]) == 5, "the register must use the same five objects"
    for obj, entry in rivals["channels"].items():
        assert set(entry["channels"]) == {"X", "Y", "Z", "VX", "VY", "VZ"}, obj


def test_every_delivered_error_respects_its_bound():
    for name, tol, row in _rows():
        bound = float(tol)
        assert row["bzt2l"]["max_err"] <= bound * 1.001, f"BZT-2L {name} {tol}"
        assert row["bzt2lp"]["max_err"] <= bound * 1.001, f"BZT-2LP {name} {tol}"
        for rival in ("zfp", "sz3"):
            cell = row.get(rival)
            if cell:
                assert cell["max_err"] <= bound * 1.05, f"{rival} {name} {tol}"


def test_rivals_json_records_both_wrapped_and_raw_cells():
    for name, _tol, row in _rows():
        for rival in ("zfp", "sz3"):
            cell = row.get(rival)
            if cell:
                assert {"ratio", "wrapped_ratio", "max_err"} <= set(cell), f"{rival} {name}"


def test_the_losses_are_still_in_the_file():
    """If a channel where SZ3 beats BZT-2LP disappears, the register stopped being honest."""
    losses = [(n, t) for n, t, r in _rows()
              if r.get("sz3") and r["sz3"]["wrapped_ratio"] > r["bzt2lp"]["ratio"] * 1.5]
    assert losses, "no channel is 1.5x worse than SZ3 - suspiciously good, check the protocol"


def test_prose_does_not_hand_type_the_pairwise_record():
    text = (ROOT / "docs" / "en" / "RIVALS.md").read_text(encoding="utf-8")
    rivals = _load("rivals.json")
    winners = f"{rivals['summary']['1e-02']['bzt2lp']['wins_vs_bzt2l']}/30"
    assert winners in text or "table:rival_summary" in text


# ------------------------------------------------------------------ predictive codec

@pytest.mark.parametrize("tol", [1e-2, 1e-4, 1e-6])
def test_predictive_roundtrip_hits_the_bound(tol):
    x = np.cumsum(np.sin(np.linspace(0.0, 50.0, 3000))) / 7.0 + 120.0
    blob, info = predictive.encode(x, tol)
    rec, meta = predictive.decode(blob)
    span = float(np.ptp(x))
    assert float(np.max(np.abs(rec - x))) <= tol * span * (1 + 1e-6)
    assert meta["order"] in predictive.ORDERS
    assert info["wrapper"] == meta["wrapper"]


def test_predictive_stream_is_self_describing():
    x = np.linspace(-3.0, 4.0, 500) ** 2
    blob, info = predictive.encode(x, 1e-3, orders=(1,), blocks=(256,))
    assert blob[:4] == predictive.MAGIC
    header = predictive.HEADER.unpack_from(blob, 0)
    assert header[1] == predictive.VERSION
    rec, meta = predictive.decode(blob)
    assert meta["wrapper"] == info["wrapper"]
    bound = 1e-3 * float(np.ptp(x))          # the tolerance is a fraction of the span
    assert float(np.max(np.abs(rec - x))) <= bound * (1 + 1e-6)


def test_predictive_refuses_a_truncated_or_foreign_stream():
    good, _ = predictive.encode(np.arange(100, dtype=float), 1e-3)
    with pytest.raises(ValueError):
        predictive.decode(b"XXXX" + good[4:])
    with pytest.raises(ValueError):
        predictive.decode(good[:predictive.HEADER.size - 4])


def test_predictive_beats_the_plain_taper_on_a_smooth_channel():
    """The reason the predictive stage exists: 19.9x became ~96x on ISS.X at 1 %."""
    rivals = _load("rivals.json")
    row = rivals["channels"]["ISS"]["channels"]["X"]["rows"]["1e-02"]
    assert row["bzt2lp"]["ratio"] > 3 * row["bzt2l"]["ratio"]


def test_solar_windows_are_measured_and_bounded():
    """Ten years is an average of regimes: the spread must be measured, not assumed."""
    d = _load("omni_long.json")
    assert len(d["windows"]) == 3
    total = sum(entry["n"] for entry in d["windows"]["2015-2018"].values())
    assert total > 3 * 8000
    worst = max(v["spread_pct"] for v in d["window_spread"].values())
    assert 5.0 < worst < 40.0, f"window spread {worst:.1f} % is either untested or alarming"

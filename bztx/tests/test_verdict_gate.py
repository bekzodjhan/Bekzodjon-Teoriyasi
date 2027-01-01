"""The verification gate must be able to fail (audit P0-3).

`bztx.run_all` exits non-zero when a stage fails, and `bztx.mathcheck` exits non-zero when any
verdict is FAIL. Before this test existed, CI printed the FAIL ids from a `python3 -c` one-liner,
which always exits 0 — so the repository shipped green while its own `mathcheck` said
`M6 FAIL: the encoder handles NaN and infinity`.
"""
import pathlib
import subprocess
import sys

from bztx import mathcheck

ROOT = pathlib.Path(__file__).resolve().parents[2]


def _rec(cid, verdict):
    return {"id": cid, "verdict": verdict}


def test_a_fail_verdict_is_a_non_zero_exit():
    assert mathcheck.exit_status([_rec("M1", "PASS"), _rec("M6", "FAIL")]) == 1


def test_conditional_is_a_documented_scope_limit_not_a_failure():
    recs = [_rec("M1", "PASS"), _rec("M4", "CONDITIONAL"), _rec("M7", "CONDITIONAL")]
    assert mathcheck.exit_status(recs) == 0


def test_all_pass_exits_zero():
    assert mathcheck.exit_status([_rec("M1", "PASS"), _rec("M13", "PASS")]) == 0


def test_the_live_check_set_has_no_fail_verdict():
    """The real run, not a fixture: this is what CI gates on."""
    res = mathcheck.run()
    failed = [r["id"] for r in res if r["verdict"] == "FAIL"]
    assert failed == [], f"mathcheck FAIL: {failed}"


def test_the_module_exits_zero_end_to_end():
    r = subprocess.run([sys.executable, "-m", "bztx.mathcheck"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]

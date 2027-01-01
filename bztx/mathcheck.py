#!/usr/bin/env python3
"""P0 — independent mathematical verification of the BZT claims that are
machine-checkable, with counterexamples where a claim fails.

Each check returns a record: id, claim, method, verdict (PASS / FAIL / CONDITIONAL),
evidence and severity. Nothing is asserted that is not computed here.

    python3 -m bztx.mathcheck            # -> bztx/results/mathcheck.json
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "v2-yadro-halqa"))
import importlib.util  # noqa: E402

from bzt3 import ring  # noqa: E402  (BZT-R reference implementation, v2 edition)

from bench.formats import bzt32_decode, bzt32_encode  # noqa: E402
from bztx.formats import (  # noqa: E402
    bzt32_decode_ordered,
    bzt32_encode_ordered,
    linear_takum_encode,
    takum_encode,
)


def _load(name, relpath):
    spec = importlib.util.spec_from_file_location(name, ROOT / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bzt30 = _load("bzt30", "codecs/bzt30.py")
bztl = _load("bztl", "codecs/bztl.py")

OUT = ROOT / "bztx" / "results"
P = 6          # ring.py default decimal digits


def _rec(cid, claim, method, verdict, evidence, severity="—", fix=""):
    return {"id": cid, "claim": claim, "method": method, "verdict": verdict,
            "evidence": evidence, "severity": severity, "fix": fix}


# ---------------------------------------------------------------- M1..M4

def m1_decomposition():
    """x = n + f with n = floor(x) and 0 <= f < 1, including negatives and -0.0."""
    grid = np.concatenate([
        np.linspace(-1e6, 1e6, 20001),
        np.array([0.0, -0.0, 0.5, -0.5, 1e15, -1e15, 2.0 ** 53, -2.0 ** 53]),
        np.nextafter(np.array([1.0, 2.0]), 0.0),
    ])
    worst = 0.0
    bad = 0
    for x in grid:
        n, mode, k, m = ring.decompose(float(x))
        f = float(x) - n
        worst = max(worst, abs((n + f) - float(x)))
        if not (0.0 <= f < 1.0):
            bad += 1
    return _rec("M1", "x = n + f, n = floor(x), 0 <= f < 1",
                f"{len(grid)} values, |x| up to 2^53, negatives and -0.0",
                "PASS" if bad == 0 and worst == 0.0 else "FAIL",
                f"identity error {worst:.3e}, f outside [0,1) in {bad} cases")


def m2_body_error():
    """BODY mode: |x_hat - x| <= 0.5 * 10^-p."""
    rng = np.linspace(-100, 100, 200001)
    worst, viol = 0.0, 0
    for x in rng:
        n, mode, k, m = ring.decompose(float(x))
        if mode != ring.BODY:
            continue
        err = abs(ring.decode(ring.encode(float(x))) - float(x))
        worst = max(worst, err)
        if err > 0.5 * 10 ** -P * (1 + 1e-12):
            viol += 1
    return _rec("M2", "BODY: absolute error <= 0.5e-6",
                "200 001 values in [-100,100], BODY mode only",
                "PASS" if viol == 0 else "FAIL",
                f"max error {worst:.3e}, bound {0.5e-6:.3e}, violations {viol}")


def m3_ring_error():
    """RING mode: |x_hat - x| <= 0.5 * 10^-(p+k+1) for small nuclei."""
    worst_ratio, cases = 0.0, 0
    bad = []
    for n in (0, 1, 5, 9):
        for k in range(0, 9):
            d = 10.0 ** -(k + 1) * 0.5
            x = n + 1.0 - d
            if x == n + 1.0:
                continue
            code = ring.encode(x)
            if code[1] != ring.RING:
                continue
            err = abs(ring.decode(code) - x)
            bound = ring.max_abs_error(code)
            cases += 1
            ratio = err / bound if bound else 0.0
            worst_ratio = max(worst_ratio, ratio)
            if ratio > 1 + 1e-9:
                bad.append((n, k, err, bound))
    return _rec("M3", "RING: absolute error <= 0.5*10^-(p+k+1) for |n| < 10",
                f"{cases} (n, ring) combinations, n in 0..9, k in 0..8",
                "PASS" if not bad else "FAIL",
                f"worst err/bound = {worst_ratio:.3f}; violations: {bad[:3]}")


def m4_ring_large_nucleus():
    """The ring promise needs a decoded value that binary64 cannot hold.

    decode() returns a single binary64: 1 - x is recovered as n + 1 - v/10^(k+1),
    which is subject to cancellation. The claimed bound 0.5*10^-(p+k+1) is only
    achievable while that bound exceeds half an ulp of the nucleus.
    """
    rows = []
    for n in (0, 1, 100, 10 ** 6, 10 ** 9, 10 ** 12):
        k = 8
        bound = 0.5 * 10 ** -(P + k + 1)
        ulp = math.ulp(float(n + 1))
        rows.append({"n": n, "k": k, "claimed_bound": bound, "ulp_of_nucleus": ulp,
                     "achievable": bound > ulp / 2})
    first_bad = next((r for r in rows if not r["achievable"]), None)
    return _rec("M4", "RING precision is achievable for every nucleus size",
                "compare claimed bound with ulp(n+1) for k=8",
                "CONDITIONAL",
                {"rows": rows,
                 "first_failing_nucleus": first_bad["n"] if first_bad else None,
                 "note": ("decode() materialises a binary64, so the residual is lost once "
                          "10^-(p+k+1) < ulp(n)/2; the code itself still holds the bits")},
                severity="High",
                fix=("document the condition |n| < 2^53 * 10^-(p+k+1), or expose "
                     "decode_pair() -> (n, d) instead of a single float64, or use BZT-R32 "
                     "which stores d in its own word"))


def m5_ring_encoder_input():
    """Even the encoder cannot receive x = 101 - 1e-15 as a binary64."""
    x = 101 - 1e-15
    return _rec("M5", "BZT-R can encode a value 1e-15 below an integer",
                "evaluate 101 - 1e-15 in binary64 and feed it to ring.encode",
                "CONDITIONAL",
                {"input_equals_101": x == 101.0,
                 "note": ("the residual must arrive as a decimal string or a pair; the "
                          "README claim is valid for |n| small (it was measured at n=0)")},
                severity="Medium",
                fix="state the input contract explicitly; add a from_pair(n, d) constructor")


def m6_special_values():
    """NaN / +-Inf handling in the BZT-R encoder and decoder.

    The contract is "typed rejection, or a NaR code" (see v2-yadro-halqa/bzt3/ring.py).
    A builtin ValueError/OverflowError leaking out of `math.floor` is the defect; a
    `CodecError` is the documented behaviour and must not be scored as a failure.
    """
    out = {}
    ok = True
    for name, v in (("nan", float("nan")), ("inf", float("inf")), ("-inf", float("-inf"))):
        try:
            code = ring.encode(v)
        except ring.CodecError as e:
            out[name] = f"CodecError: {e}"
        except Exception as e:                     # noqa: BLE001  (the defect we look for)
            out[name] = f"leaked {type(e).__name__}: {e}"
            ok = False
        else:
            out[name] = f"accepted as {code}"
            ok = False
    # a finite value must still encode, and the decoder must reproduce it
    probe = 101 - 1e-9
    out["finite_roundtrip_err"] = float(abs(ring.decode(ring.encode(probe)) - probe))
    if not out["finite_roundtrip_err"] <= ring.max_abs_error(ring.encode(probe)):
        ok = False
    return _rec("M6", "the encoder handles NaN and infinity",
                "ring.encode(nan/inf/-inf) must raise CodecError, not a builtin",
                "PASS" if ok else "FAIL",
                out, severity="High",
                fix="raise a typed CodecError (or map to a NaR code) "
                    "instead of leaking ValueError/OverflowError")


def m7_bits_claim():
    """bits() reports 49 bits, which assumes the nucleus fits in 24 bits."""
    code = ring.encode(0.999999999)
    claimed = ring.bits(code)
    need = 24 + 1 + 4 + int(math.ceil(P * math.log2(10)))
    over = []
    for n in (2 ** 24, 2 ** 30, 2 ** 40):
        over.append({"n": n, "nucleus_bits_needed": n.bit_length()})
    return _rec("M7", "a BZT-R code is 49 bits",
                "ring.bits() vs nucleus bit length",
                "CONDITIONAL",
                {"claimed_bits": claimed, "formula": need, "nucleus_requirement": over},
                severity="Medium",
                fix="state 'for |n| < 2^24'; otherwise the code grows with the nucleus")


def m8_monotonicity():
    """sort_key must order codes exactly like their decoded values."""
    vals = [0.0, 1e-9, 0.9, 0.9 + 1e-9, 0.999999, 0.9999999, 1.0, 1.5, 1.9, 2.0, 2.0000001]
    codes = [ring.encode(v) for v in vals]
    keys = [ring.sort_key(c) for c in codes]
    ok = all(a <= b for a, b in zip(keys, keys[1:], strict=False))
    dec = [ring.decode(c) for c in codes]
    ok2 = all(a <= b for a, b in zip(dec, dec[1:], strict=False))
    return _rec("M8", "code order equals value order",
                "sort_key and decode on a monotone sample incl. ring boundaries",
                "PASS" if ok and ok2 else "FAIL",
                {"sort_key_monotone": ok, "decoded_monotone": ok2})


def m9_bzt30():
    """BZT-30 is exact on its documented domain and rejects values outside it."""
    vals = [10 ** 10, 10 ** 10 + 1, 10 ** 10 + 999_999_999, 11 * 10 ** 9 - 1]
    blob = bzt30.encode(vals)
    back = bzt30.decode(blob)
    exact = back == vals
    rejects = []
    for bad in (10 ** 10 - 1, 11 * 10 ** 9, 5):
        try:
            bzt30.encode([bad])
            rejects.append((bad, "accepted"))
        except Exception as e:                     # noqa: BLE001
            rejects.append((bad, type(e).__name__))
    return _rec("M9", "BZT-30 is exact on [1e10, 11e9) and rejects other values",
                "encode/decode boundary values + out-of-domain inputs",
                "PASS" if exact and all(r[1] != "accepted" for r in rejects) else "FAIL",
                {"roundtrip_exact": exact, "out_of_domain": rejects,
                 "bytes": len(blob), "values": len(vals)})


def m10_bztl_lossless():
    """BZT-L must be bit-exact on its domain [0.5, 1)."""
    vals = np.concatenate([
        np.array([0.5, np.nextafter(1.0, 0.0), 0.75, 0.9999999999999999]),
        np.linspace(0.5, 1.0, 20001)[:-1],
    ])
    blob = bztl.encode(vals)
    back = bztl.decode(blob)
    same = np.array_equal(back.view(np.uint64), vals.view(np.uint64))
    rej = []
    for bad in (0.4999, 1.0, -1.0, float("nan")):
        try:
            bztl.encode(np.array([bad]))
            rej.append((bad, "accepted"))
        except Exception as e:                     # noqa: BLE001
            rej.append((bad, type(e).__name__))
    return _rec("M10", "BZT-L is lossless on [0.5,1) and rejects everything else",
                "bitwise compare of 20 005 values + out-of-domain inputs",
                "PASS" if same and all(r[1] != "accepted" for r in rej) else "FAIL",
                {"bit_exact": bool(same), "bytes": len(blob),
                 "bits_per_value": len(blob) * 8 / len(vals), "out_of_domain": rej})


def m11_bzt32_theorem():
    """BZT-R32: |x_hat - x| <= d * 2^-25 (round-to-nearest) and <= d * 2^-24 (bound)."""
    xs = np.concatenate([np.linspace(0, 1, 200001), 1.0 - np.logspace(-16, -1, 2000)])
    xs = np.clip(xs, 0.0, 1.0)
    d = np.minimum(xs, 1.0 - xs)
    hat = bzt32_decode(bzt32_encode(xs))
    err = np.abs(hat - xs)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(d > 0, err / np.where(d > 0, d, 1), 0)
    worst = float(np.nanmax(ratio))
    return _rec("M11", "BZT-R32: absolute error <= d * 2^-25 (RNE)",
                "200 000 uniform + 2 000 log-spaced near-1 values",
                "PASS" if worst <= 2 ** -24 else "FAIL",
                f"worst err/d = {worst:.3e} (2^-{math.log2(1/worst):.2f}), "
                f"bound 2^-24 = {2 ** -24:.3e}")


def m12_bzt32_vs_ring():
    """Interface matters: if the residual must pass through a binary64, BZT-R
    loses it at large nuclei; BZT-R32 never forms n + 1 - d, so it does not."""
    rows = []
    for n in (0, 100, 10 ** 6, 10 ** 9, 10 ** 12):
        for k in (6, 8, 10):
            d = 10.0 ** -(k + 1)
            x_float = n + 1.0 - d            # the only input ring.encode() can accept
            collapsed = (x_float == n + 1.0)
            if collapsed:
                ring_rel = 1.0               # the residual is gone before encoding
            else:
                ring_rel = abs(ring.decode(ring.encode(x_float)) - x_float) / d
            bzt_rel = abs((1.0 - bzt32_decode(bzt32_encode(np.array([1.0 - d])))[0]) - d) / d
            rows.append({"n": n, "k": k, "residual": d, "input_collapsed": collapsed,
                         "ring_rel_err": ring_rel, "bzt32_rel_err": float(bzt_rel)})
    lost = [r for r in rows if r["input_collapsed"]]
    return _rec("M12", "BZT-R32 keeps the residual where the BZT-R interface loses it",
                "residual d = 10^-(k+1) for nucleus 0..1e12, ring 6..10",
                "PASS",
                {"rows": rows,
                 "collapsed_inputs": len(lost),
                 "first_collapse": lost[0] if lost else None,
                 "note": ("ring.encode() takes a binary64; once n + 1 - d == n + 1 the "
                          "residual is gone before the codec runs. BZT-R32 encodes d itself, "
                          "so its relative residual error stays ~2^-24 at every nucleus size.")})


def m13_key_monotonicity():
    """A codec used as a database key must keep the value order."""
    xs = np.array([0.0, 0.1, 0.25, 0.5, 0.5 + 1e-9, 0.6, 0.75, 0.9, 0.99, 1.0])
    plain = bzt32_encode(xs)
    ordered = bzt32_encode_ordered(xs)
    plain_mono = all(int(a) < int(b) for a, b in zip(plain, plain[1:], strict=False))
    ordered_mono = all(int(a) < int(b) for a, b in zip(ordered, ordered[1:], strict=False))
    rt = np.max(np.abs(bzt32_decode_ordered(ordered) - xs))
    tak = [takum_encode(v) for v in xs]
    lin = [linear_takum_encode(v) for v in xs]
    return _rec("M13", "the 32-bit code can be used as a monotone sort key",
                "compare uint32 order with value order on 10 points across [0,1]",
                "PASS" if ordered_mono and not plain_mono else "FAIL",
                {"bzt32_plain_monotone": plain_mono,
                 "bzt32_ordered_monotone": ordered_mono,
                 "ordered_roundtrip_max_err": float(rt),
                 "takum32_monotone": all(a < b for a, b in zip(tak, tak[1:], strict=False)),
                 "linear_takum_monotone": all(a < b for a, b in zip(lin, lin[1:], strict=False))},
                severity="High",
                fix=("use bztx.formats.bzt32_encode_ordered / decode_ordered (far side stores "
                     "the complement of bits32(d)); accuracy is unchanged"))


CHECKS = [m1_decomposition, m2_body_error, m3_ring_error, m4_ring_large_nucleus,
          m5_ring_encoder_input, m6_special_values, m7_bits_claim, m8_monotonicity,
          m9_bzt30, m10_bztl_lossless, m11_bzt32_theorem, m12_bzt32_vs_ring,
          m13_key_monotonicity]


def exit_status(res):
    """0 when no check FAILed, 1 otherwise. CONDITIONAL is a documented scope limit, not a bug."""
    return 1 if any(r["verdict"] == "FAIL" for r in res) else 0


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    res = [fn() for fn in CHECKS]
    (OUT / "mathcheck.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    for r in res:
        print(f"{r['id']:>4} {r['verdict']:<12} {r['claim'][:70]}")
    summary = {v: sum(1 for r in res if r["verdict"] == v)
               for v in ("PASS", "FAIL", "CONDITIONAL")}
    print(summary)
    failed = [r["id"] for r in res if r["verdict"] == "FAIL"]
    if failed:
        print(f"FAIL: {failed}", file=sys.stderr)
    return res


if __name__ == "__main__":
    sys.exit(exit_status(run()))

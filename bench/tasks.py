"""Three measurement tasks: (A) AI probability residuals, (B) telemetry,
(C) guidance residuals and long accumulation.

Everything is deterministic: inputs are analytic functions of the sample index,
there is no random number generator anywhere in this file.
"""
from __future__ import annotations

import math

import numpy as np

from .formats import (FORMATS, bzt32_encode, bzt32_decode, f32_roundtrip,
                      posit_encode, posit_decode)

# --------------------------------------------------------------- helpers

def err_stats(exact, approx, *, tiny=1e-300):
    """Absolute and relative error statistics (relative guarded by `tiny`)."""
    e = np.asarray(exact, dtype=np.float64)
    a = np.asarray(approx, dtype=np.float64)
    diff = a - e
    rel = np.abs(diff) / np.maximum(np.abs(e), tiny)
    return {
        "max_abs": float(np.max(np.abs(diff))),
        "mean_abs": float(np.mean(np.abs(diff))),
        "rmse": float(math.sqrt(float(np.mean(diff ** 2)))),
        "max_rel": float(np.max(rel)),
        "mean_rel": float(np.mean(rel)),
    }


# --------------------------------------------------------------- task A

def logit_gap_p(gap: float) -> float:
    """Top-1 probability of a two-class softmax with logit gap `gap`."""
    return 1.0 / (1.0 + math.exp(-gap))


def task_a_probability(gaps=None, formats=None, posit_limit=None):
    """Relative error of the residual (1 - p) as p -> 1.

    The reference residual is analytic (d = e^-g / (1 + e^-g)) so the comparison
    is not polluted by the cancellation inside `1 - p`. The value handed to every
    format is nevertheless a binary64 number p = 1 - d, which is what a model
    would actually emit: the residual a binary64 *representation* can carry is
    therefore bounded near 1.1e-16, and that floor is reported for float64 too.
    """
    gaps = gaps if gaps is not None else [1.0, 2.0, 4.0, 8.0, 12.0, 16.0, 20.0,
                                          24.0, 28.0, 32.0]
    d_exact = np.array([math.exp(-g) / (1.0 + math.exp(-g)) for g in gaps])
    p_input = 1.0 - d_exact                     # binary64 input to the formats
    rows = []
    for name, (fn, nbytes) in FORMATS.items():
        if posit_limit is not None and name.startswith("posit"):
            keep = [i for i, d in enumerate(d_exact) if d >= 10 ** -4]
        else:
            keep = list(range(len(d_exact)))
        p = p_input[keep]
        d = d_exact[keep]
        stored = fn(p)
        d_stored = 1.0 - stored
        for k, i in enumerate(keep):
            rows.append({
                "format": name,
                "bytes_per_value": nbytes,
                "one_minus_p_exact": float(d[k]),
                "residual_rel_err": float(abs(d_stored[k] - d[k]) / d[k]),
                "value_abs_err": float(abs(stored[k] - p[k])),
                "input_abs_err": float(abs(p[k] - (1.0 - d[k]))),
            })
    return rows


def softmax(logits: np.ndarray) -> np.ndarray:
    z = logits - logits.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def task_a_softmax(rows_n: int = 2000, classes: int = 8, weak_formats: int = 100000):
    """Softmax score vectors as produced by a classifier head, deterministic."""
    i = np.arange(classes, dtype=np.float64)
    j = np.arange(rows_n, dtype=np.float64)[:, None]
    logits = 1.5 * np.sin(0.0007 * j + 0.9 * i) + 0.4 * np.cos(0.013 * j * i)
    exact = softmax(logits)
    out = {}
    for name, (fn, nbytes) in FORMATS.items():
        if name.startswith("posit"):
            ex = exact[:weak_formats]
            st = fn(ex.ravel()).reshape(ex.shape)
        else:
            ex = exact
            st = fn(ex.ravel()).reshape(ex.shape)
        s = err_stats(ex, st)
        s["bytes_per_value"] = nbytes
        s["sum_drift"] = float(np.max(np.abs(st.sum(axis=1) - 1.0)))
        s["rows"] = int(ex.shape[0])
        out[name] = s
    return out


def task_a_cross_entropy(steps: int = 1_000_000, p_target: float = 1.0 - 1e-6):
    """Accumulate -log(p) over `steps` samples, p slightly below 1."""
    k = np.arange(steps, dtype=np.float64)
    p = p_target - 1e-9 * np.sin(0.001 * k)          # deterministic wobble
    exact = float(np.sum(-np.log(p)))                # float64 reference
    out = {}
    for name, (fn, nbytes) in FORMATS.items():
        if name.startswith("posit"):
            continue
        stored = fn(p)
        with np.errstate(divide="ignore"):
            acc = float(np.sum(-np.log(stored)))
        out[name] = {
            "steps": steps,
            "loss_exact": exact,
            "loss_from_format": acc,
            "rel_err": float(abs(acc - exact) / abs(exact)),
            "abs_err": float(abs(acc - exact)),
        }
    # posit on a shorter run (scalar encoder): report its own step count
    short = 100_000
    ps = p[:short]
    exact_s = float(np.sum(-np.log(ps)))
    enc = [posit_encode(v) for v in ps]
    dec = np.array([posit_decode(c) for c in enc])
    acc = float(np.sum(-np.log(dec)))
    out["posit32"] = {"steps": short, "loss_exact": exact_s, "loss_from_format": acc,
                      "rel_err": float(abs(acc - exact_s) / abs(exact_s)),
                      "abs_err": float(abs(acc - exact_s))}
    out["_reference_steps"] = steps
    return out


# --------------------------------------------------------------- task B

MU = 398600.4418          # km^3/s^2
A_SEMI = 7000.0           # km
ECC = 0.0005
PERIOD = 2 * math.pi * math.sqrt(A_SEMI ** 3 / MU)


def _kepler_E(t: np.ndarray) -> np.ndarray:
    M = 2 * math.pi * t / PERIOD
    E = M.copy()
    for _ in range(60):                       # deterministic Newton iteration
        E = E - (E - ECC * np.sin(E) - M) / (1 - ECC * np.cos(E))
    return E


def telemetry(n: int = 100_000) -> dict[str, np.ndarray]:
    """Analytic Kepler orbit + deterministic housekeeping channels."""
    t = np.arange(n, dtype=np.float64)
    E = _kepler_E(t)
    b = A_SEMI * math.sqrt(1 - ECC ** 2)
    x = A_SEMI * (np.cos(E) - ECC)
    y = b * np.sin(E)
    z = 12.0 * np.sin(0.37 * E + 0.2)
    r = np.sqrt(x * x + y * y + z * z)
    vx = -A_SEMI * np.sin(E) * (2 * math.pi / PERIOD) / (1 - ECC * np.cos(E))
    vy = b * np.cos(E) * (2 * math.pi / PERIOD) / (1 - ECC * np.cos(E))
    vz = 12.0 * 0.37 * np.cos(0.37 * E + 0.2) * (2 * math.pi / PERIOD) / (1 - ECC * np.cos(E))
    return {
        "pos_x_km": x, "pos_y_km": y, "pos_z_km": z, "altitude_km": r - 6371.0,
        "vel_x_kms": vx, "vel_y_kms": vy, "vel_z_kms": vz,
        "bus_temp_K": 293.0 + 18.0 * np.sin(0.9 * E) + 2.0 * np.cos(0.05 * t / PERIOD * 6.283),
        "battery_V": 28.4 - 0.35 * np.cos(0.5 * E),
    }


def _block_normalise(v: np.ndarray, block: int):
    n = len(v)
    pad = (-n) % block
    vv = np.concatenate([v, np.repeat(v[-1:], pad)]) if pad else v
    b = vv.reshape(-1, block)
    lo = b.min(axis=1)
    hi = b.max(axis=1)
    rng = np.where(hi - lo > 0, hi - lo, 1.0)
    u = (b - lo[:, None]) / rng[:, None]
    return u.ravel()[:n], lo, hi, rng


def _block_denormalise(u: np.ndarray, lo, hi, rng, block: int) -> np.ndarray:
    n = len(u)
    pad = (-n) % block
    uu = np.concatenate([u, np.zeros(pad)]) if pad else u
    b = uu.reshape(-1, block)
    v = b * rng[:, None] + lo[:, None]
    return v.ravel()[:n]


def task_b_telemetry(n: int = 100_000, block: int = 512, mode: str = "raw",
                     posit_max: int = 60_000):
    """Block-normalised storage + reconstruction error and byte count."""
    chans = telemetry(n)
    out = {}
    for ch, values in chans.items():
        rows = {}
        for name, (fn, nbytes) in FORMATS.items():
            v = values
            if name.startswith("posit") and n > posit_max:
                v = values[:posit_max]
            nv = len(v)
            if mode == "delta":
                d = np.diff(v, prepend=v[0])
                u, lo, hi, rng = _block_normalise(d, block)
                u2 = fn(u)
                d2 = _block_denormalise(u2, lo, hi, rng, block)
                rec = np.cumsum(d2)
                base = v[0]
                rec = rec + (base - rec[0])
                exact = v
            else:
                u, lo, hi, rng = _block_normalise(v, block)
                u2 = fn(u)
                rec = _block_denormalise(u2, lo, hi, rng, block)
                exact = v
            blocks = (nv + block - 1) // block
            rows[name] = {
                **err_stats(exact, rec),
                "bytes": int(nv * nbytes + blocks * 16),
                "bytes_per_value": float((nv * nbytes + blocks * 16) / nv),
                **_drift(exact, rec),
            }
        out[ch] = rows
    return out


def _drift(exact: np.ndarray, approx: np.ndarray) -> dict:
    span = float(np.max(exact) - np.min(exact))
    final = float(abs(approx[-1] - exact[-1]))
    return {"final_abs_err": final,
            "final_err_vs_span": float(final / span) if span else 0.0}


# --------------------------------------------------------------- task C

def task_c_normalised(n: int = 50_000, posit_max: int = 40_000):
    """1 - cos(theta) between exact and stored unit vectors."""
    t = np.arange(n, dtype=np.float64)
    ang = 0.002 * t
    tilt = 0.13 * np.sin(0.0004 * t)
    v = np.stack([np.cos(ang) * np.cos(tilt),
                  np.sin(ang) * np.cos(tilt),
                  np.sin(tilt)], axis=1)
    v = v / np.linalg.norm(v, axis=1, keepdims=True)
    # reference direction at 1e-6 rad offset: 1 - cos is a small, boundary-like number
    ref = np.array([1.0, 0.0, 0.0])
    exact = 1.0 - v @ ref
    out = {}
    for name, (fn, nbytes) in FORMATS.items():
        vv = v if n <= posit_max else v[:posit_max]
        ex = exact[:len(vv)]
        # store each component as (sign-folded) magnitude in [0,1] then rebuild
        stored = fn(np.clip(np.abs(vv).ravel(), 0.0, 1.0)).reshape(vv.shape)
        stored = stored * np.sign(vv)
        approx = 1.0 - stored @ ref
        s = err_stats(ex, approx, tiny=1e-12)
        s["bytes"] = int(vv.size * nbytes)
        s["vectors"] = int(len(vv))
        s["residual_rel_err_median"] = float(np.median(np.abs(approx - ex) / np.maximum(ex, 1e-12)))
        out[name] = s
    return out


def task_c_accumulation(steps_list=(10 ** 4, 10 ** 5), dt: float = 1.0,
                        target: float = 0.2):
    """Long integration with the value stored in the format at every step.

    x += v*dt, v += a*dt, both kept in the format after each step. The state is
    scaled so that x stays well inside [0, 0.5), i.e. inside the region where
    BZT-R32 is defined to be bit-identical to binary32. The point of this test is
    to show that BZT-R32 does *not* improve plain magnitude accumulation - the
    boundary case is measured separately by `task_c_endpoint`.
    """
    out = {}
    for name in ("float64", "float32", "bzt32"):
        rows = []
        for steps in steps_list:
            # acceleration chosen so the final position is `target` (< 0.5):
            # the state then stays in the region where BZT-R32 == binary32
            accel = 2.0 * target / (dt * dt * steps * (steps + 1.0))
            x = 0.0
            v = 0.0
            for _ in range(steps):
                v += accel * dt
                x += v * dt
                if name == "float32":
                    x = float(np.float32(x))
                    v = float(np.float32(v))
                elif name == "bzt32":
                    x = float(bzt32_decode(bzt32_encode(np.array([x])))[0])
                    v = float(bzt32_decode(bzt32_encode(np.array([v])))[0])
            n = np.arange(1, steps + 1, dtype=np.float64)
            exact = dt * dt * n * (n + 1.0) / 2.0 * accel
            rows.append({
                "steps": steps,
                "final_position": float(x),
                "final_abs_err": float(abs(x - exact[-1])),
                "final_rel_err": float(abs(x - exact[-1]) / exact[-1]),
            })
        out[name] = rows
    return out


def task_c_accumulation_long(steps_list=(10 ** 6, 10 ** 7), dt: float = 1.0,
                             target: float = 0.2):
    """Vectorised long runs (1e6, 1e7 steps) for float32 / float64.

    BZT-R32 is bit-identical to binary32 inside [0, 0.5) (see the test suite), so
    it is not re-run here: the sequential measurement at 1e5 steps already shows
    the two series coincide digit for digit.
    """
    out = {}
    for name in ("float64", "float32"):
        rows = []
        for steps in steps_list:
            accel = 2.0 * target / (dt * dt * steps * (steps + 1.0))
            a = np.full(steps, accel * dt)
            if name == "float64":
                v = np.cumsum(a)
                x = np.cumsum(v * dt)
            else:
                v = np.cumsum(a.astype(np.float32)).astype(np.float32)
                x = np.cumsum((v * np.float32(dt)).astype(np.float32)).astype(np.float32)
            n = np.arange(1, steps + 1, dtype=np.float64)
            exact = dt * dt * n * (n + 1.0) / 2.0 * accel
            rows.append({"steps": steps,
                         "final_abs_err": float(abs(float(x[-1]) - exact[-1])),
                         "final_rel_err": float(abs(float(x[-1]) - exact[-1]) / exact[-1])})
        out[name] = rows
    return out


def task_c_endpoint(ends=(1 - 1e-3, 1 - 1e-6, 1 - 1e-9), steps: int = 200_000):
    """Accumulate a normalised budget up to just below 1 and measure the margin error.

    The quantity of interest is the *remaining* margin 1 - x, which is what a
    guidance loop actually uses. The accumulator is scaled so that x -> 1.
    """
    rows = []
    k = np.arange(1, steps + 1, dtype=np.float64)
    shape = k * (k + 1.0) / 2.0
    shape = shape / shape[-1]                     # x in (0,1], monotone, ends at 1
    for target in ends:
        x = shape * target                        # ends at `target`, margin 1 - target
        margin = 1.0 - x
        for name, (fn, nbytes) in FORMATS.items():
            stored = fn(np.clip(x, 0.0, 1.0))
            m2 = 1.0 - stored
            rows.append({
                "format": name,
                "target": float(target),
                "margin_exact": float(1.0 - target),
                "margin_stored": float(m2[-1]),
                "margin_rel_err": float(abs(m2[-1] - margin[-1]) / margin[-1]),
                "bytes_per_value": nbytes,
                "steps": steps,
            })
    return rows


def fn_norm(x: np.ndarray, scale: float) -> np.ndarray:
    """Normalise to [0,1], store in BZT-R32, decode, rescale."""
    u = np.clip(x / scale, 0.0, 1.0)
    return bzt32_decode(bzt32_encode(u))


def task_c_small_sum(n: int = 1_000_000, posit_max: int = 100_000):
    """Sum of many tiny deterministic corrections; relative error of the total."""
    k = np.arange(n, dtype=np.float64)
    r = 1e-9 * (1.0 + 0.5 * np.sin(0.0009 * k))
    exact = float(np.sum(r))                      # float64 accumulation
    out = {}
    for name, (fn, nbytes) in FORMATS.items():
        vals = r if n <= posit_max else r[:posit_max]
        stored = fn(vals)
        out[name] = {
            "steps": int(len(vals)),
            "sum_exact": exact if n <= posit_max else float(np.sum(vals)),
            "sum_from_format": float(np.sum(stored, dtype=np.float64)),
            "rel_err": float(abs(float(np.sum(stored, dtype=np.float64)) -
                                 (exact if n <= posit_max else float(np.sum(vals)))) /
                             (exact if n <= posit_max else float(np.sum(vals)))),
        }
    return out

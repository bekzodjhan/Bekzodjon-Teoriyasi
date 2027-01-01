"""BZT 5-nashr: barcha o'lchovlar shu skriptda hisoblanadi.

Har bir raqam shu fayl tomonidan haqiqatan hisoblanadi; kitob hech qanday
qo'lda kiritilgan natijani ishlatmaydi. Natija: out/results5.json.
"""

import json
import math
import os
import platform
import struct
import subprocess
import sys
import time
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from core import ring, frame  # noqa: E402

RNG = np.random.default_rng(20261222)
OUT = {}


def cpu_name():
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def dist_of(x):
    """Distance to the nearest integer boundary for x in [0, 1)."""
    return np.minimum(x, 1.0 - x)


# ---------------------------------------------------------------- ring codec
def exp_roundtrip():
    n = 200_000
    x = RNG.random(n)
    x[: n // 3] = 1.0 - 10.0 ** RNG.uniform(-9, -1, n // 3)
    codes = [ring.encode(float(v)) for v in x]
    back = np.array([ring.decode(c) for c in codes])
    dist = dist_of(x)
    abs_err = np.abs(back - x)
    return {
        "n": n,
        "distinct_codes": len(set(codes)),
        "max_abs": float(abs_err.max()),
        "max_rel_dist": float((abs_err / dist).max()),
        "median_rel_dist": float(np.median(abs_err / dist)),
        "exact_share": float((abs_err == 0).mean()),
        "max_rel_x": float((abs_err / x).max()),
    }


def exp_residual_curve():
    """Median/max residual error of float32 vs BZT-R32 across d decades."""
    rows = []
    for e in range(-9, 0):
        lo, hi = 10.0 ** e, 10.0 ** (e + 1)
        d = 10.0 ** RNG.uniform(math.log10(lo), math.log10(hi), 20_000)
        x = 1.0 - d
        f32 = np.float32(x).astype(np.float64)
        r32 = np.array([ring.decode(ring.encode(float(v))) for v in x])
        e_f = np.abs(f32 - x) / d
        e_r = np.abs(r32 - x) / d
        rows.append({
            "decade": f"1e{e}..1e{e + 1}",
            "f32_median": float(np.median(e_f)),
            "f32_max": float(e_f.max()),
            "ring_median": float(np.median(e_r)),
            "ring_max": float(e_r.max()),
            "gain": float(np.median(e_f) / np.median(e_r)) if np.median(e_r) > 0 else None,
        })
    return rows


def _bf16(x):
    b = np.float32(x).view(np.uint32).astype(np.uint64)
    rounded = (b + 0x7FFF + ((b >> 16) & 1)) & 0xFFFF0000
    return rounded.astype(np.uint32).view(np.float32).astype(np.float64)


def exp_shootout():
    n = 20_000
    sets = {
        "near1": 1.0 - 10.0 ** RNG.uniform(-7, -1, n),
        "uniform": RNG.random(n),
        "near0": 10.0 ** RNG.uniform(-7, -1, n),
    }
    out = {}
    for name, x in sets.items():
        d = dist_of(x)
        cand = {
            "float32": np.float32(x).astype(np.float64),
            "bfloat16": _bf16(x),
            "float16": np.float16(x).astype(np.float64),
            "fixed32": np.round(x * (2 ** 32 - 1)) / (2 ** 32 - 1),
            "BZT-R32": np.array([ring.decode(ring.encode(float(v))) for v in x]),
        }
        out[name] = {}
        for k, v in cand.items():
            err = np.abs(v - x)
            rel = err / d
            rel = rel[np.isfinite(rel)]
            out[name][k] = [float(np.median(rel)), float(rel.max()), float(err.max())]
    return out


def exp_order():
    n = 1_000_000
    x = np.concatenate([RNG.random(n // 2), 1.0 - 10.0 ** RNG.uniform(-9, -1, n // 2)])
    vals = x.tolist()
    k32 = [ring.order_key(v) for v in vals]
    k64 = [ring.order_key64(v) for v in vals]
    p32 = sorted(zip(vals, k32))
    p64 = sorted(zip(vals, k64))
    strict32 = sum(1 for i in range(1, n) if p32[i][1] < p32[i - 1][1])
    ties32 = sum(1 for i in range(1, n) if p32[i][1] == p32[i - 1][1])
    strict64 = sum(1 for i in range(1, n) if p64[i][1] < p64[i - 1][1])
    ties64 = sum(1 for i in range(1, n) if p64[i][1] == p64[i - 1][1])
    # ring index alone (the first-edition rule) is V-shaped, so it cannot sort
    idx = [int(math.floor(-math.log10(max(ring.split(v)[1], 1e-300)))) for v in vals]
    pidx = sorted(zip(vals, idx))
    viol_idx = sum(1 for i in range(1, n) if pidx[i][1] < pidx[i - 1][1])
    ties_idx = sum(1 for i in range(1, n) if pidx[i][1] == pidx[i - 1][1])
    # resolution: values float64 cannot separate but the ring key can
    # 16 residuals that binary64 cannot separate at all
    ds = [2.0 ** -50 + k * 2.0 ** -64 for k in range(16)]
    collapse = {
        "values": 16,
        "float64_distinct": len({1.0 - d for d in ds}),
        "ring_keys_distinct": len({ring.key_from_pair(1, d) for d in ds}),
        "float64_distinct_in_x": len({float(np.float64(1.0 - d)) for d in ds}),
    }
    return {"n": n, "strict32": strict32, "ties32": ties32,
            "strict64": strict64, "ties64": ties64,
            "violations_ring_index": viol_idx, "ties_ring_index": ties_idx,
            "collapse": collapse}


def exp_bits():
    domain = 10 ** 9
    return {
        "domain_log2": math.log2(domain),
        "bzt30_bits": 30,
        "bzt30_overhead_bits": 30 - math.log2(domain),
        "mantissa_bits_6dec": math.ceil(math.log2(10 ** 6)),
        "mantissa_bits_5dec": math.ceil(math.log2(10 ** 5)),
        "fixed_bits_1e6": math.ceil(math.log2(10 ** 6 + 1)),
        "fixed_bits_1e7": math.ceil(math.log2(10 ** 7 + 1)),
        "ring_bits_32": 32,
        "entropy_uniform_1e9": math.log2(domain),
    }


# ------------------------------------------------------- decimal ring model
def _dec_model_err(d, threshold, digits=6):
    """One-sided ring model: ring mode when d >= threshold, else body mode.

    ring mode : d = y * 10**-(k+1), y in [1,10), y kept with `digits` digits
    body mode : fraction kept with `digits` decimals (absolute step 10**-digits)
    Returns the worst-case relative error on d.
    """
    if d >= threshold:
        return 0.5 * 10.0 ** -(digits - 1)
    return 0.5 * 10.0 ** -digits / d


def exp_threshold():
    bands = [(0.1, 0.5), (0.01, 0.1), (0.001, 0.01), (1e-6, 1e-3)]
    out = {}
    for t in (0.9, 0.99, 0.999):
        out[str(t)] = [max(_dec_model_err(d, t) for d in
                           (10.0 ** RNG.uniform(math.log10(a), math.log10(b), 2000)))
                       for a, b in bands]
    out["two_sided"] = [2.0 ** -24] * len(bands)
    out["bands"] = [f"{a:g} … {b:g}" for a, b in bands]
    return out


# ------------------------------------------------------------- compression
def exp_compression():
    n = 1_000_000
    block = 250
    out = {}
    sets = {
        "silliq (sinus)": np.sin(np.linspace(0, 40, n)),
        "tasodifiy": RNG.random(n),
        "klaster": np.repeat(RNG.random(n // 50), 50)[:n],
        "saralangan": np.sort(RNG.random(n)),
    }
    for name, raw in sets.items():
        x = raw.astype(np.float32)
        blocks = x[: n // block * block].reshape(-1, block)
        lo = blocks.min(axis=1, keepdims=True)
        step = (blocks.max(axis=1, keepdims=True) - lo) / 15.0
        step = np.where(step == 0, 1.0, step)
        q = np.clip(np.round((blocks - lo) / step), 0, 15).astype(np.uint8)
        nib = (q[:, 0::2] | (q[:, 1::2] << 4)).tobytes()      # 2 values per byte
        nblocks = blocks.shape[0]
        side = nblocks * 8                                     # float32 min + step per block
        base = x.nbytes
        z_nib = len(zlib.compress(nib, 6))
        z_raw = len(zlib.compress(x.tobytes(), 6))
        rec = (q.astype(np.float32) * step + lo).reshape(-1).astype(np.float64)
        ref = blocks.reshape(-1).astype(np.float64)
        mse = max(float(np.mean((ref - rec) ** 2)), 1e-30)
        snr = 10 * math.log10(float(np.mean(ref ** 2)) / mse)
        out[name] = [base / (len(nib) + side), base / (side + z_nib), snr, base / z_raw]
    out["random_zlib"] = len(zlib.compress(RNG.integers(0, 256, 1_000_000, dtype=np.uint8).tobytes(), 6)) / 1e6
    return out


# ----------------------------------------------------------- science cases
def _case(x):
    d = float(dist_of(np.float64(x)))
    f32 = float(np.float32(x))
    r32 = ring.decode(ring.encode(x))
    return {"d": d, "f32": abs(f32 - x) / d, "ring": abs(r32 - x) / d,
            "f32_abs": abs(f32 - x), "ring_abs": abs(r32 - x)}


def exp_science():
    out = {}
    # 1. 1 - 1e-10 (matematik ayirish)
    out["math"] = _case(1.0 - 1e-10)
    # 2. LHC: 7 TeV proton, gamma = E/mc^2, 1-beta ~ 1/(2 gamma^2)
    E, m = 7000.0, 0.938272
    gamma = E / m
    d = 1.0 / (2 * gamma ** 2)
    out["lhc"] = _case(1.0 - d)
    out["lhc_gamma"] = gamma
    # 3. gravitatsion vaqt sekinlashishi: GM/(R c^2)
    G, M, R, c = 6.67430e-11, 5.9722e24, 6.371e6, 299792458.0
    dg = G * M / (R * c * c)
    out["grav"] = _case(1.0 - dg)
    out["grav_us_per_day"] = dg * 86400 * 1e6
    # 4. sinaps izi: exp(-dt/tau), dt = 0.1 ms, tau = 1000 s
    dt, tau = 1e-4, 1000.0
    dn = dt / tau
    out["neuro"] = _case(1.0 - dn)
    out["neuro_d"] = dn
    # 5. DNK: xato ehtimoli 1e-10, diploid genom
    pd = 1e-10
    out["dna"] = _case(1.0 - pd)
    out["dna_mut"] = pd * 6.2e9
    # 6. Grover simulyatsiyasi: 10 kubit, 25 iteratsiya, muvaffaqiyatsizlik ehtimoli
    N, it = 2 ** 10, 25
    theta = math.asin(1 / math.sqrt(N))
    p_fail = math.cos((2 * it + 1) * theta) ** 2
    out["grover"] = _case(1.0 - p_fail)
    out["grover_it"] = it
    out["grover_p"] = p_fail
    # 7. softmax: 10 sinf, bitta logit 20, qolganlari 0
    logits = np.array([20.0] + [0.0] * 9)
    z = np.exp(logits - logits.max())
    p = z / z.sum()
    q = 1.0 - p[0]
    out["ai"] = _case(1.0 - q)
    out["ai_loss"] = [-math.log(float(p[0])), -math.log(float(np.float32(p[0])))]
    return out


def exp_iteration():
    """1e7 marta (1 - 1e-7) ga ko'paytirish: kutilgan qiymat e^-1."""
    steps = 10_000_000
    k = 1.0 - 1e-7
    enc, dec = ring.encode, ring.decode
    f32 = np.float32(1.0)
    k32 = np.float32(k)
    for _ in range(steps):
        f32 = np.float32(f32 * k32)
    x = 1.0
    for _ in range(steps):
        x = dec(enc(x * k))
    xd = 1.0
    for _ in range(steps):
        xd *= k
    # storage pattern: arithmetic in double, ring32 only when writing
    xs = 1.0
    for i in range(steps):
        xs *= k
        if i % 1000 == 0:
            xs = dec(enc(xs))
    truth = math.exp(-1.0)
    return {
        "steps": steps, "true": truth,
        "f32": float(f32), "f32_rel": abs(float(f32) - truth) / truth,
        "ring32_state": x, "ring32_rel": abs(x - truth) / truth,
        "double": xd, "double_rel": abs(xd - truth) / truth,
        "ring_store": xs, "ring_store_rel": abs(xs - truth) / truth,
    }


# ---------------------------------------------------- frame-of-reference test
def exp_frame():
    n = 1_000_000
    sets = {
        "uniform 1e9": RNG.integers(0, 10 ** 9, n, dtype=np.int64),
        "ketma-ket": np.arange(10_000_000_000, 10_000_000_000 + n, dtype=np.int64),
        "kam kardinallik": RNG.integers(0, 7, n, dtype=np.int64),
        "klasterlangan": (10 ** 9 + RNG.integers(0, 5000, n, dtype=np.int64)),
        "vaqt belgilari": np.sort(RNG.integers(0, 86_400_000, n, dtype=np.int64)),
    }
    out = {}
    for name, vals in sets.items():
        t0 = time.perf_counter()
        glob = frame.pack(vals)
        t1 = time.perf_counter()
        blk = frame.pack(vals, block=1024)
        t2 = time.perf_counter()
        assert frame.unpack(glob) == list(vals)
        assert frame.unpack(blk) == list(vals)
        t3 = time.perf_counter()
        raw32 = len(zlib.compress(vals.astype(np.uint32).tobytes(), 6))
        out[name] = {
            "bytes_uint64": n * 8,
            "bytes_uint32": n * 4,
            "bytes_global": len(glob),
            "bytes_block": len(blk),
            "bytes_zlib32": raw32,
            "ms_encode_global": (t1 - t0) * 1e3,
            "ms_encode_block": (t2 - t1) * 1e3,
            "ms_decode_block": (t3 - t2) * 1e3,
            "exact": True,
        }
    return out


def exp_audit():
    """Re-run the v4.0 unit suites that ship in the package."""
    base = os.path.join(ROOT, "audit_v4", "Bekzodjon_Theory_4_0")
    res = {}
    if not os.path.isdir(base):
        return {"available": False}
    for name, args in {
        "core": ["-m", "unittest", "discover", "-s", "core/tests"],
        "qhcp": ["-m", "unittest", "discover", "-s", "BZT_QHCP/tests"],
    }.items():
        p = subprocess.run([sys.executable] + args, cwd=base, capture_output=True, text=True)
        tail = (p.stderr or p.stdout).strip().splitlines()
        res[name] = {"ok": p.returncode == 0, "summary": tail[-3] if tail else ""}
    gns = os.path.join(base, "source_archive_review", "BZT_GNS_v0_1_Research_Package",
                       "BZT_GNS_v0_1", "bzt_gns.py")
    if os.path.exists(gns):
        p = subprocess.run([sys.executable, gns, "test"], capture_output=True, text=True)
        res["gns"] = {"ok": p.returncode == 0, "summary": (p.stdout or p.stderr).strip()[:120]}
    return res


def _bench_exe():
    src = os.path.join(ROOT, "bench", "pack_bench.cpp")
    exe = os.path.join(ROOT, "bench", "pack_bench")
    if os.path.exists(exe) and os.access(exe, os.X_OK):
        return exe
    if not os.path.exists(src):
        return None
    p = subprocess.run(["g++", "-O3", "-march=native", "-std=c++17", "-fopenmp",
                        src, "-o", exe], capture_output=True, text=True)
    return exe if p.returncode == 0 else None


def exp_pack_bench():
    exe = _bench_exe()
    if exe is None:
        return {"available": False, "why": "g++ topilmadi yoki bench/pack_bench.cpp yo‘q"}
    out = {}
    for threads in (1, 4):
        p = subprocess.run([exe, "50000000", "5", str(threads)], capture_output=True, text=True)
        if p.returncode != 0:
            return {"available": False, "why": (p.stderr or "")[:200]}
        out[str(threads)] = json.loads(p.stdout)
    # the v4.0 codec, rebuilt here, for a like-for-like reference point
    v4 = os.path.join(ROOT, "audit_v4", "Bekzodjon_Theory_4_0", "source_archive_review",
                      "BZT_Complete_Research_HPC_AI_Package", "BZT_Complete_Research_Package",
                      "src", "bzt_hpc.cpp")
    if os.path.exists(v4):
        p = subprocess.run(["g++", "-O3", "-std=c++17", "-fopenmp", v4, "-o", "/tmp/bzt_v4"],
                           capture_output=True, text=True)
        if p.returncode == 0:
            q = subprocess.run(["/tmp/bzt_v4", "10000000", "5", "4"], capture_output=True, text=True)
            out["v4"] = q.stdout.strip().splitlines()
    return out


def main():
    OUT["meta"] = {
        "cpu": cpu_name(),
        "cores": os.cpu_count(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "date": time.strftime("%Y-%m-%d"),
        "seed": 20261222,
    }
    steps = [
        ("ring_roundtrip", exp_roundtrip),
        ("residual", exp_residual_curve),
        ("shootout", exp_shootout),
        ("order", exp_order),
        ("bits", exp_bits),
        ("threshold", exp_threshold),
        ("compression", exp_compression),
        ("science", exp_science),
        ("iteration", exp_iteration),
        ("frame", exp_frame),
        ("audit", exp_audit),
        ("pack", exp_pack_bench),
    ]
    for name, fn in steps:
        t0 = time.perf_counter()
        OUT[name] = fn()
        print(f"[ok] {name:14s} {time.perf_counter() - t0:6.1f}s", flush=True)

    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    with open(os.path.join(ROOT, "out", "results5.json"), "w") as fh:
        json.dump(OUT, fh, indent=1, ensure_ascii=False)
    print("\n-> out/results5.json")
    print(json.dumps({k: OUT[k] for k in ("ring_roundtrip", "order", "iteration")}, indent=1)[:1200])


if __name__ == "__main__":
    main()

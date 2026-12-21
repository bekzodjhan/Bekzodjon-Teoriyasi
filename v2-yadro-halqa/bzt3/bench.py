"""BZT-R o'lchovlari: aniqlik, bitlar, tartib, o'tish."""

import json
import math
import os
import random
import struct

from . import ring

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")


def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def precision_table():
    rows = []
    for k in range(0, 9):
        x = 1.0 - math.pi * (10.0 ** -(k + 1))
        code = ring.encode(x, p=6)
        ring_err = abs(ring.decode(code) - x)
        fixed = round(x * 1e6) / 1e6
        fixed_err = abs(fixed - x)
        float_err = abs(f32(x) - x)
        rows.append(
            {
                "ring": k,
                "x": x,
                "mode": "halqa" if code[1] == ring.RING else "tana",
                "fixed_err": fixed_err,
                "ring_err": ring_err,
                "float_err": float_err,
                "gain": (fixed_err / ring_err) if ring_err else float("inf"),
            "distance": 1.0 - (x - math.floor(x)),
            }
        )
    return rows


def bits_table(error_budget=1e-6):
    rows = []
    for k in range(0, 9):
        need = math.ceil(-math.log10(2 * error_budget)) - 1 - k
        need = max(0, need)
        ring_bits = 8 + 1 + 4 + math.ceil(need * math.log2(10))
        fixed_bits = 8 + math.ceil(-math.log10(2 * error_budget) * math.log2(10))
        rows.append({"ring": k, "ring_bits": ring_bits, "fixed_bits": fixed_bits, "saved": fixed_bits - ring_bits})
    return rows


def boundary_data(n=200000, seed=7):
    rnd = random.Random(seed)
    data = []
    for _ in range(n):
        k = rnd.randint(0, 8)
        u = rnd.uniform(1.0, 9.999)
        data.append((k, 1.0 - u * (10.0 ** -(k + 1))))
    return data


def average_bits(data, error_budget=1e-6):
    fixed_bits = 8 + math.ceil(-math.log10(2 * error_budget) * math.log2(10))
    total_ring = 0
    total_fixed = 0
    for k, _x in data:
        need = max(0, math.ceil(-math.log10(2 * error_budget)) - 1 - k)
        total_ring += 8 + 1 + 4 + math.ceil(need * math.log2(10))
        total_fixed += fixed_bits
    return total_ring / len(data), total_fixed / len(data)


def softmax_like(n=200000, seed=11):
    rnd = random.Random(seed)
    data = []
    for _ in range(n):
        if rnd.random() < 0.85:
            k = rnd.randint(1, 6)
            u = rnd.uniform(1.0, 9.999)
            data.append((k, 1.0 - u * (10.0 ** -(k + 1))))
        else:
            data.append((0, rnd.random()))
    return data


def catastrophic():
    a = f32(1.0)
    b = f32(1.0 - 1e-7)
    diff = a - b
    x = 1.0 - 1e-7
    code = ring.encode(x, p=6)
    return {
        "float32": diff,
        "ring": 1.0 - ring.decode(code),
        "ring_code": ring.to_string(code),
        "exact": 1e-7,
    }


def ordering_check(n=20000, seed=3):
    rnd = random.Random(seed)
    vals = sorted(rnd.uniform(0, 5) for _ in range(n))
    keys = [ring.sort_key(ring.encode(v, p=6)) for v in vals]
    violations = sum(1 for a, b in zip(keys, keys[1:]) if a > b)
    return 1.0 - violations / (n - 1)


def roundtrip(n=20000, seed=5):
    rnd = random.Random(seed)
    worst = 0.0
    for _ in range(n):
        x = rnd.uniform(0, 1000)
        code = ring.encode(x, p=6)
        err = abs(ring.decode(code) - x)
        worst = max(worst, err / max(ring.max_abs_error(code, p=6), 1e-18))
    return worst


def transition():
    out = []
    for x in (0.9, 0.99, 0.999, 0.9999, 0.999999, 1.0, 1.5):
        code = ring.encode(x, p=6)
        out.append({"x": x, "code": list(code), "text": ring.to_string(code), "decoded": ring.decode(code)})
    return out


def main():
    results = {
        "precision": precision_table(),
        "bits": bits_table(),
        "boundary": average_bits(boundary_data()),
        "softmax": average_bits(softmax_like()),
        "catastrophic": catastrophic(),
        "ordering": ordering_check(),
        "roundtrip_worst_ratio": roundtrip(),
        "transition": transition(),
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "bzt3_results.json"), "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print("halqa | x            | tana/halqa | turg'un xato | halqa xato | yutuq")
    for r in results["precision"]:
        print("%5d | %.12f | %-6s | %.2e | %.2e | %8.0fx" % (r["ring"], r["x"], r["mode"], r["fixed_err"], r["ring_err"], r["gain"]))
    print()
    print("halqa | halqa bit | turg'un bit | tejaldi")
    for r in results["bits"]:
        print("%5d | %9d | %11d | %7d" % (r["ring"], r["ring_bits"], r["fixed_bits"], r["saved"]))
    print()
    print("chegara ma'lumot: halqa %.1f bit, turg'un %.1f bit" % results["boundary"])
    print("softmax ma'lumot: halqa %.1f bit, turg'un %.1f bit" % results["softmax"])
    print("katastrofik:", results["catastrophic"])
    print("tartib mosligi: %.4f" % results["ordering"])
    print("roundtrip eng katta nisbat: %.3f" % results["roundtrip_worst_ratio"])
    print("o'tish:", [(t["x"], t["text"]) for t in results["transition"]])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""BZT ni birja ma'lumotida sinash: aniqlik, chegara va hisob-kitob xatosi.

Bu skript BZT dan savdo signali izlamaydi — format signal bermaydi. U uchta
o'lchanadigan savolga javob beradi:

  1. Narxni float32 da saqlash birja tick'iga nisbatan qanchalik xato beradi?
  2. Tick chegarasidagi masofani (stop/limit) qaysi format to'g'ri ajratadi?
  3. Ko'p bitimdan keyin PnL yig'indisi qanchalik suzib ketadi?

Ma'lumot: Binance public REST (kalitsiz). Har juftlik uchun oxirgi 1000 ta trade.
"""
from __future__ import annotations

import json
import struct
import urllib.request
from decimal import Decimal, getcontext

getcontext().prec = 40

API = "https://data-api.binance.vision/api/v3"
SYMBOLS = ("BTCUSDT", "ETHUSDT", "DOGEUSDT")


# ---------- 32-bit formatlar ----------

def f32(x: float) -> float:
    return struct.unpack("<f", struct.pack("<f", x))[0]


def bits_of(x: float) -> int:
    return struct.unpack("<I", struct.pack("<f", x))[0]


def f32_of(u: int) -> float:
    return struct.unpack("<f", struct.pack("<I", u & 0xFFFFFFFF))[0]


def bzt_encode(x: float) -> int:
    """BZT-R32: x in [0,1) -> 32-bit code (sign bit = side flag, payload = distance)."""
    side = 0 if x <= 0.5 else 1
    d = x if side == 0 else 1.0 - x
    return (side << 31) | (bits_of(f32(d)) & 0x7FFFFFFF)


def bzt_decode(code: int) -> float:
    d = f32_of(code & 0x7FFFFFFF)
    return d if not (code & 0x80000000) else 1.0 - d


def scale_for(price: float) -> float:
    """Narxni [0.5, 1) ga keltiradigan 2 ning darajasi."""
    s = 1.0
    while price / s >= 1.0:
        s *= 2.0
    while price / s < 0.5:
        s /= 2.0
    return s


# ---------- ma'lumot ----------

def get_json(path: str):
    with urllib.request.urlopen(f"{API}{path}", timeout=30) as r:
        return json.loads(r.read().decode())


def load_symbol(symbol: str):
    info = get_json(f"/exchangeInfo?symbol={symbol}")["symbols"][0]
    tick = Decimal(next(f["tickSize"] for f in info["filters"] if f["filterType"] == "PRICE_FILTER"))
    trades = get_json(f"/trades?symbol={symbol}&limit=1000")
    prices = [Decimal(t["price"]) for t in trades]
    return tick, prices


# ---------- testlar ----------

def check_representability(prices, tick: Decimal):
    """float32 xatosi tick birligida."""
    errs = []
    exact = 0
    for p in prices:
        pv = float(p)
        got = Decimal(repr(f32(pv)))
        e = abs(got - p) / tick
        errs.append(float(e))
        exact += int(got == p)
    errs.sort()
    return {
        "n": len(prices),
        "exact_recovery_pct": round(100.0 * exact / len(prices), 2),
        "mean_err_ticks": round(sum(errs) / len(errs), 4),
        "p99_err_ticks": round(errs[int(0.99 * len(errs))], 4),
        "max_err_ticks": round(errs[-1], 4),
    }


def check_boundary(prices, tick: Decimal, ks=(1, 2, 5, 10)):
    """p ni p ± k*tick bilan solishtirish (ikki tomonga): float32 tartibni buzadimi?"""
    out = {}
    for k in ks:
        flips = 0
        comparisons = 0
        for p in prices:
            for sign in (1, -1):
                level = p + tick * k * sign
                pf, lf = f32(float(p)), f32(float(level))
                comparisons += 1
                if sign > 0 and not pf < lf:
                    flips += 1
                if sign < 0 and not pf > lf:
                    flips += 1
        out[f"{k}_tick"] = {"comparisons": comparisons, "order_flips": flips}
    return out


def check_sub_tick(prices, tick: Decimal, divisions=(10, 100, 1000, 10_000, 100_000)):
    """tick dan kichik masofani qaysi format ajratadi?"""
    out = {}
    for div in divisions:
        d = tick / div
        ok_f32 = ok_bzt = 0
        for p in prices:
            a, b = Decimal(p), Decimal(p) + d
            xa, xb = float(a), float(b)
            scale = scale_for(xa)
            ok_f32 += int(f32(xa) != f32(xb))
            ok_bzt += int(bzt_decode(bzt_encode(xa / scale)) != bzt_decode(bzt_encode(xb / scale)))
        out[f"tick/{div}"] = {"float32": ok_f32, "bzt_r32": ok_bzt, "n": len(prices)}
    return out


def check_unit_distance():
    """[0.5,1) da x -> 1: d = 1-x nisbiy xatosi (I2 teoremasining amaliy ko'rinishi)."""
    rows = []
    for exp in (2, 4, 6, 8, 10):
        d = 10.0 ** -exp
        x = 1.0 - d
        e_f32 = abs((1.0 - f32(x)) - d) / d
        e_bzt = abs((1.0 - bzt_decode(bzt_encode(x))) - d) / d
        rows.append({"d": f"1e-{exp}", "float32_d_rel_err": float(f"{e_f32:.3e}"),
                     "bzt_d_rel_err": float(f"{e_bzt:.3e}")})
    return rows


def check_pnl_drift(trades=200_000, fee_bps=10, price=46_337.08, qty=0.001):
    """Bir xil bitimlar: decimal, float64, float32 — yig'indi qanchalik suriladi."""
    fee = Decimal(fee_bps) / Decimal(10_000)
    notional = Decimal(str(price)) * Decimal(str(qty))
    total_dec = Decimal(0)
    f64 = 0.0
    f32acc = 0.0
    for _ in range(trades):
        total_dec += notional * fee
        f64 += float(notional * fee)
        f32acc = f32(f32acc + f32(float(notional * fee)))

    drift32 = float(total_dec) - f32acc
    return {
        "trades": trades,
        "fee_bps_per_side": fee_bps,
        "total_fee_usdt": round(float(total_dec), 2),
        "float64_drift_usdt": float(f"{float(total_dec) - f64:.6e}"),
        "float32_drift_usdt": round(drift32, 6),
        "float32_drift_ticks": round(drift32 / 0.01, 4),
        "float32_drift_pct": float(f"{100 * drift32 / float(total_dec):.4f}"),
    }


def breakeven(tp_pct, sl_pct, fee_pct_side):
    """TP/SL va komissiya berilganda zararsiz yutuq foizi."""
    tp = tp_pct - 2 * fee_pct_side
    sl = sl_pct + 2 * fee_pct_side
    return round(100 * sl / (tp + sl), 2)


def main():
    report = {"source": "Binance public REST (data-api.binance.vision)", "symbols": {}}
    for sym in SYMBOLS:
        tick, prices = load_symbol(sym)
        report["symbols"][sym] = {
            "tick_size": str(tick),
            "last_price": str(prices[-1]),
            "representability": check_representability(prices, tick),
            "boundary": check_boundary(prices, tick),
            "sub_tick": check_sub_tick(prices, tick),
        }
        print(sym, "->", report["symbols"][sym]["representability"], flush=True)

    report["unit_distance"] = check_unit_distance()
    report["pnl_drift"] = check_pnl_drift()
    report["breakeven_win_rate"] = {
        "tp1_sl1_fee0.10": breakeven(1.0, 1.0, 0.1),
        "tp2_sl1_fee0.10": breakeven(2.0, 1.0, 0.1),
        "tp1_sl1_fee0.075": breakeven(1.0, 1.0, 0.075),
        "tp0.5_sl0.5_fee0.10": breakeven(0.5, 0.5, 0.1),
    }
    with open("exchange_results.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: report[k] for k in ("unit_distance", "pnl_drift", "breakeven_win_rate")},
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

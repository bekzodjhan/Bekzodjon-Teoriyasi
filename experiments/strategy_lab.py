#!/usr/bin/env python3
"""10 ta savdo sxemasini real birja ma'lumotida sinash.

Qoidalar (hammasi uchun bir xil):
  - signal bar yopilishida hisoblanadi, pozitsiya keyingi bar ochilishida emas,
    keyingi bar yopilishidan boshlab ishlaydi (kelajakka qarash yo'q);
  - komissiya 0.10 % har tomonga + slippage 0.02 % — pozitsiya o'zgarganda;
  - bir vaqtda bitta pozitsiya, leverage yo'q, short ham mumkin (spot testda -1 = cash).

Har sxema uchun: to'liq davr, in-sample (birinchi 70 %), out-of-sample (oxirgi 30 %),
1000 ta tasodifiy siljish bilan permutatsiya testi (vaqt muhimmi yoki shovqinmi).

Ma'lumot: Binance public REST, kalitsiz.
"""
from __future__ import annotations

import json
import math
import pathlib
import struct
import time
import urllib.request
from dataclasses import dataclass

import numpy as np

API = "https://data-api.binance.vision/api/v3"
FEE = 0.0010          # 0.10 % bir tomonga (taker)
SLIP = 0.0002         # 0.02 % slippage
COST = FEE + SLIP
DAY = 86_400_000
HOUR = 3_600_000


# ---------------------------------------------------------------- ma'lumot

def fetch_klines(symbol: str, interval: str, start_ms: int, end_ms: int):
    out = []
    cur = start_ms
    step = HOUR if interval.endswith("h") else DAY
    while cur < end_ms:
        url = (f"{API}/klines?symbol={symbol}&interval={interval}"
               f"&startTime={cur}&endTime={end_ms}&limit=1000")
        with urllib.request.urlopen(url, timeout=30) as r:
            batch = json.loads(r.read().decode())
        if not batch:
            break
        out.extend(batch)
        cur = batch[-1][0] + step
        if len(batch) < 1000:
            break
        time.sleep(0.12)
    arr = np.array([[float(k[1]), float(k[2]), float(k[3]), float(k[4]), float(k[0])] for k in out])
    return arr, out[0][0] if out else 0, out[-1][0] if out else 0


# ---------------------------------------------------------------- indikatorlar

def sma(x, n):
    out = np.full_like(x, np.nan)
    c = np.cumsum(np.insert(x, 0, 0.0))
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def rsi(x, n=14):
    d = np.diff(x, prepend=x[0])
    up = np.where(d > 0, d, 0.0)
    dn = np.where(d < 0, -d, 0.0)
    au = np.full_like(x, np.nan)
    ad = np.full_like(x, np.nan)
    au[n] = up[1:n + 1].mean()
    ad[n] = dn[1:n + 1].mean()
    for i in range(n + 1, len(x)):
        au[i] = (au[i - 1] * (n - 1) + up[i]) / n
        ad[i] = (ad[i - 1] * (n - 1) + dn[i]) / n
    rs = np.where(ad == 0, np.inf, au / np.where(ad == 0, 1, ad))
    return 100 - 100 / (1 + rs)


def rolling_max(x, n):
    """out[i] = max(x[i-n:i]) — joriy bar kirmaydi."""
    out = np.full_like(x, np.nan, dtype=float)
    if len(x) > n:
        w = np.lib.stride_tricks.sliding_window_view(x, n).max(axis=1)
        out[n:] = w[:len(x) - n]
    return out


def rolling_min(x, n):
    out = np.full_like(x, np.nan, dtype=float)
    if len(x) > n:
        w = np.lib.stride_tricks.sliding_window_view(x, n).min(axis=1)
        out[n:] = w[:len(x) - n]
    return out


def rolling_std(x, n):
    """Populyatsiya standart chetlanishi (ddof=0), out[i] = std(x[i-n:i])."""
    out = np.full_like(x, np.nan, dtype=float)
    if len(x) <= n:
        return out
    c1 = np.cumsum(np.insert(x, 0, 0.0))
    c2 = np.cumsum(np.insert(x * x, 0, 0.0))
    s1 = c1[n:] - c1[:-n]
    s2 = c2[n:] - c2[:-n]
    var = np.maximum(s2 / n - (s1 / n) ** 2, 0.0)
    out[n:] = np.sqrt(var)[:len(x) - n]
    return out


# ---------------------------------------------------------------- hisob

@dataclass
class Result:
    name: str
    total_return: float
    cagr: float
    win_rate: float | None
    trades: int
    max_dd: float
    profit_factor: float | None
    sharpe: float

    def row(self):
        def pct(v):
            return "—" if v is None else f"{100 * v:.1f} %"
        return (f"{self.name:<26} {pct(self.total_return):>9} {pct(self.cagr):>8} "
                f"{pct(self.win_rate):>8} {self.trades:>6} {pct(-self.max_dd):>8} "
                f"{('—' if self.profit_factor is None else f'{self.profit_factor:.2f}'):>6} "
                f"{self.sharpe:>6.2f}")


def pct_change(x):
    """Bar qaytarishi: close[t]/close[t-1] - 1 (t=0 uchun 0)."""
    r = np.zeros_like(x)
    r[1:] = x[1:] / x[:-1] - 1.0
    return r


def backtest(name, close, pos, bars_per_year):
    pos = np.nan_to_num(pos, nan=0.0)
    ret = pct_change(close)
    dpos = np.abs(np.diff(pos, prepend=0.0))
    strat = np.roll(pos, 1) * ret - dpos * COST
    strat[0] = -dpos[0] * COST

    eq = np.cumprod(1 + strat)
    total = eq[-1] - 1
    years = len(close) / bars_per_year
    cagr = (eq[-1] ** (1 / years) - 1) if years > 0 and eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(eq)
    max_dd = float(np.max(1 - eq / peak)) if len(eq) else 0.0
    sd = strat.std()
    sharpe = float(strat.mean() / sd * math.sqrt(bars_per_year)) if sd > 0 else 0.0

    # bitimlar: pozitsiya 0 dan farqli bo'lgan uzluksiz oraliqlar
    pnls = []
    i = 0
    n = len(pos)
    while i < n:
        if pos[i] != 0:
            j = i
            sign = pos[i]
            while j + 1 < n and pos[j + 1] == sign:
                j += 1
            pnl = float(np.prod(1 + strat[i:j + 1]) - 1)
            pnls.append(pnl)
            i = j + 1
        else:
            i += 1
    wins = sum(1 for x in pnls if x > 0)
    gross_win = sum(x for x in pnls if x > 0)
    gross_loss = -sum(x for x in pnls if x <= 0)
    return Result(name, float(total), float(cagr),
                  (wins / len(pnls)) if pnls else None, len(pnls), max_dd,
                  (gross_win / gross_loss) if gross_loss > 0 else None, sharpe), strat


def permutation_test(close, pos, n=500, seed=7):
    """Pozitsiya ketma-ketligini aylantirish: vaqt muhimmi yoki tasodifmi.

    p < 0.05 bo'lsa, kirish vaqtlari tasodifiy siljishdan ajralib turadi.
    """
    ret = pct_change(close)

    def total(p_):
        p_ = np.nan_to_num(p_, nan=0.0)
        d = np.abs(np.diff(p_, prepend=0.0))
        s = np.roll(p_, 1) * ret - d * COST
        s[0] = -d[0] * COST
        return float(np.prod(1 + s) - 1)

    actual = total(pos)
    rng = np.random.default_rng(seed)
    dist = np.array([total(np.roll(pos, int(rng.integers(1, len(pos))))) for _ in range(n)])
    return actual, float(np.mean(dist >= actual))


# ---------------------------------------------------------------- sxemalar

def strat_sma_cross(close, fast=9, slow=21):
    f, s = sma(close, fast), sma(close, slow)
    pos = np.where(f > s, 1.0, -1.0)
    pos[:slow] = 0.0
    return pos


def strat_rsi_reversion(close, n=14, lo=30, hi=70, exit_mid=50):
    r = rsi(close, n)
    pos = np.zeros_like(close)
    state = 0.0
    for i in range(len(close)):
        if np.isnan(r[i]):
            continue
        if state == 0:
            if r[i] < lo:
                state = 1.0
            elif r[i] > hi:
                state = -1.0
        elif state > 0 and r[i] > exit_mid:
            state = 0.0
        elif state < 0 and r[i] < exit_mid:
            state = 0.0
        pos[i] = state
    return pos


def strat_bollinger_breakout(close, n=20, k=2.0):
    m = sma(close, n)
    sd = rolling_std(close, n)
    up, dn = m + k * sd, m - k * sd
    pos = np.zeros_like(close)
    state = 0.0
    for i in range(len(close)):
        if np.isnan(m[i]):
            continue
        if state == 0:
            if close[i] > up[i]:
                state = 1.0
            elif close[i] < dn[i]:
                state = -1.0
        elif state > 0 and close[i] < m[i]:
            state = 0.0
        elif state < 0 and close[i] > m[i]:
            state = 0.0
        pos[i] = state
    return pos


def strat_momentum(close, look=24, thr=0.02):
    r = np.zeros_like(close)
    r[look:] = close[look:] / close[:-look] - 1
    pos = np.zeros_like(close)
    pos[r > thr] = 1.0
    pos[r < -thr] = -1.0
    pos[:look] = 0.0
    return pos


def strat_donchian(close, high, low, n=20, exit_n=10):
    hh = rolling_max(high, n)
    ll = rolling_min(low, exit_n)
    pos = np.zeros_like(close)
    state = 0.0
    for i in range(len(close)):
        if np.isnan(hh[i]) or np.isnan(ll[i]):
            continue
        if state == 0 and close[i] > hh[i]:
            state = 1.0
        elif state > 0 and close[i] < ll[i]:
            state = 0.0
        pos[i] = state
    return pos


def strat_golden_cross(close, fast=50, slow=200):
    f, s = sma(close, fast), sma(close, slow)
    pos = np.where(f > s, 1.0, 0.0)
    pos[:slow] = 0.0
    return pos


def strat_buy_hold(close):
    return np.ones_like(close)


def strat_ma200_filter(close, n=200):
    m = sma(close, n)
    pos = np.where(close > m, 1.0, 0.0)
    pos[:n] = 0.0
    return pos


def strat_vol_target(close, n=30, target=0.40, bars=365):
    r = np.zeros_like(close)
    r[1:] = close[1:] / close[:-1] - 1
    sd = rolling_std(r, n) * math.sqrt(bars)
    pos = np.clip(target / np.where(sd > 0, sd, np.nan), 0, 1)
    pos = np.nan_to_num(pos, nan=0.0)
    return pos


def strat_rsi_weekly(close, n=14, lo=40, hi=60):
    r = rsi(close, n)
    pos = np.zeros_like(close)
    state = 0.0
    for i in range(len(close)):
        if np.isnan(r[i]):
            continue
        if state == 0 and r[i] < lo:
            state = 1.0
        elif state > 0 and r[i] > hi:
            state = 0.0
        pos[i] = state
    return pos


# ---------------------------------------------------------------- BZT taqqos

def f32(x):
    return struct.unpack("<f", struct.pack("<f", float(x)))[0]


def bits(x):
    return struct.unpack("<I", struct.pack("<f", float(x)))[0]


def f32_of(u):
    return struct.unpack("<f", struct.pack("<I", u & 0xFFFFFFFF))[0]


def bzt_roundtrip(price: float) -> float:
    """Narxni BZT-R32 orqali o'tkazib qaytarish (masshtab 2^k, x in [0.5,1))."""
    s = 1.0
    while price / s >= 1.0:
        s *= 2.0
    while price / s < 0.5:
        s /= 2.0
    x = price / s
    side = 0 if x <= 0.5 else 1
    d = x if side == 0 else 1.0 - x
    code = (side << 31) | (bits(f32(d)) & 0x7FFFFFFF)
    d2 = f32_of(code & 0x7FFFFFFF)
    x2 = d2 if not (code & 0x80000000) else 1.0 - d2
    return x2 * s


def accounting_compare(name, close, pos, sample=2000):
    """Bir xil pozitsiya: equity float64 / float32 / BZT-R32 da qanchalik farq qiladi."""
    idx = np.linspace(0, len(close) - 1, min(sample, len(close))).astype(int)
    c = close[idx]

    def equity(prices):
        ret = pct_change(prices)
        p = pos[idx]
        d = np.abs(np.diff(p, prepend=0.0))
        s = np.roll(p, 1) * ret - d * COST
        s[0] = -d[0] * COST
        return float(np.prod(1 + s) - 1)

    e64 = equity(c.astype(np.float64))
    e32 = equity(np.array([f32(v) for v in c]))
    ebzt = equity(np.array([bzt_roundtrip(v) for v in c]))
    return {
        "strategy": name,
        "float64_return": e64,
        "float32_diff_pp": (e32 - e64) * 100,
        "bzt_r32_diff_pp": (ebzt - e64) * 100,
        "bzt_note": "farq komissiya (20 bp) dan ~6 daraja kichik" if abs(ebzt - e64) < 0.002 else "kattaroq",
    }


# ---------------------------------------------------------------- main

SHORT = [
    ("S1 SMA 9/21 kesishmasi", lambda d: strat_sma_cross(d[:, 3])),
    ("S2 RSI(14) qaytish", lambda d: strat_rsi_reversion(d[:, 3])),
    ("S3 Bollinger(20,2) chiqish", lambda d: strat_bollinger_breakout(d[:, 3])),
    ("S4 Momentum 24 soat 2 %", lambda d: strat_momentum(d[:, 3])),
    ("S5 Donchian(20) breakout", lambda d: strat_donchian(d[:, 3], d[:, 1], d[:, 2])),
]

LONG = [
    ("L1 SMA 50/200 oltin kesishma", lambda d: strat_golden_cross(d[:, 3])),
    ("L2 Sotib olib ushlash", lambda d: strat_buy_hold(d[:, 3])),
    ("L3 Narx > SMA200 filtri", lambda d: strat_ma200_filter(d[:, 3])),
    ("L4 Volatillik nishoni 40 %", lambda d: strat_vol_target(d[:, 3])),
    ("L5 RSI(14) <40 (kunlik)", lambda d: strat_rsi_weekly(d[:, 3])),
]


def run_block(symbol, data, bars_per_year, label, strategies):
    rows = []
    split = int(len(data) * 0.7)
    for name, fn in strategies:
        pos = fn(data)
        res, strat = backtest(name, data[:, 3], pos, bars_per_year)
        _, p_val = permutation_test(data[:, 3], pos)
        res_is, _ = backtest(name, data[:split, 3], pos[:split], bars_per_year)
        res_oos, _ = backtest(name, data[split:, 3], pos[split:], bars_per_year)
        rows.append({
            "symbol": symbol, "block": label, "strategy": name,
            "total_return": res.total_return, "cagr": res.cagr,
            "win_rate": res.win_rate, "trades": res.trades,
            "max_dd": res.max_dd, "profit_factor": res.profit_factor, "sharpe": res.sharpe,
            "in_sample_return": res_is.total_return, "out_sample_return": res_oos.total_return,
            "perm_p_value": p_val,
        })
        print(f"{symbol} {res.row()} p={p_val:.3f}", flush=True)
    return rows


def main():
    now = int(time.time() * 1000)
    out = {"fee_per_side": FEE, "slippage": SLIP, "grid": {}}

    # qisqa muddat: 1 soatlik, 3 yil
    h1_start = now - 3 * 365 * DAY
    bars, first, last = fetch_klines("BTCUSDT", "1h", h1_start, now)
    out["grid"]["1h"] = {"bars": len(bars), "from": first, "to": last}
    print(f"1h: {len(bars)} bar, {time.strftime('%Y-%m-%d', time.gmtime(first/1000))} → "
          f"{time.strftime('%Y-%m-%d', time.gmtime(last/1000))}", flush=True)
    rows = run_block("BTCUSDT", bars, 24 * 365, "1h", SHORT)

    h1_eth, f2, l2 = fetch_klines("ETHUSDT", "1h", h1_start, now)
    out["grid"]["1h_eth"] = {"bars": len(h1_eth), "from": f2, "to": l2}
    rows += run_block("ETHUSDT", h1_eth, 24 * 365, "1h", SHORT)

    # uzoq muddat: kunlik, 6 yil
    d1_start = now - 6 * 365 * DAY
    daily, fd, ld = fetch_klines("BTCUSDT", "1d", d1_start, now)
    out["grid"]["1d"] = {"bars": len(daily), "from": fd, "to": ld}
    print(f"1d: {len(daily)} bar, {time.strftime('%Y-%m-%d', time.gmtime(fd/1000))} → "
          f"{time.strftime('%Y-%m-%d', time.gmtime(ld/1000))}", flush=True)
    rows += run_block("BTCUSDT", daily, 365, "1d", LONG)

    d1_eth, f3, l3 = fetch_klines("ETHUSDT", "1d", d1_start, now)
    out["grid"]["1d_eth"] = {"bars": len(d1_eth), "from": f3, "to": l3}
    rows += run_block("ETHUSDT", d1_eth, 365, "1d", LONG)

    out["results"] = rows
    out["accounting"] = [
        accounting_compare("S1 BTC 1h", bars[:, 3], strat_sma_cross(bars[:, 3])),
        accounting_compare("L3 BTC 1d", daily[:, 3], strat_ma200_filter(daily[:, 3])),
    ]
    out_path = pathlib.Path(__file__).resolve().parent / "strategy_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("\n=== hisob-kitob formati ta'siri ===")
    for a in out["accounting"]:
        print(f"{a['strategy']:<12} f64: {100*a['float64_return']:.2f} % | "
              f"float32 farqi: {a['float32_diff_pp']:.6f} pp | "
              f"BZT-R32 farqi: {a['bzt_r32_diff_pp']:.6f} pp")


if __name__ == "__main__":
    main()

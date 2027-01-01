#!/usr/bin/env python3
"""Portfel sinovi: 10 sxema × 15 juftlik × 2 taymfreym, $100 boshlang'ich kapital.

Qo'shimcha: stop-loss (sug'urta) varianti, portfel darajasidagi ko'rsatkichlar,
in-sample/out-of-sample bo'linish, blok-bootstrap bilan 1 yillik natija oralig'i,
Bonferroni chegarasi (ko'p test muammosi).

Barcha raqamlar experiments/portfolio_results.json ga yoziladi.
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys
import time
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import strategy_lab as L  # noqa: E402

API = "https://data-api.binance.vision/api/v3"
START_CAPITAL = 100.0
TOP_N = 15
MIN_BARS = {"1h": 17_000, "1d": 1_800}   # ~2 yil 1h, ~5 yil 1d
YEAR_1H = 24 * 365
LEVERAGED = re.compile(r"(UP|DOWN|BULL|BEAR)USDT$|[23][LS]USDT$")
# AQSh aksiyalarining tokenlashtirilgan versiyalari va stablecoin'lar chiqarib tashlanadi
STOCK_B = re.compile(r"^(NVDA|SOXL|SOXS|MSTR|SPCX|TSLA|AAPL|MSFT|AMZN|GOOGL|META|COIN|HOOD|"
                     r"CRCL|PLTR|AMD|INTC|QQQ|SPY|AVGO|NFLX|ORCL|IBM)B$")
STABLE = {"USDC", "USD1", "RLUSD", "XUSD", "FDUSD", "TUSD", "BUSD", "DAI", "USDP",
          "AEUR", "EUR", "GBP", "U", "USDE", "USDS", "PYUSD"}


def get_json(path):
    with urllib.request.urlopen(f"{API}{path}", timeout=30) as r:
        return json.loads(r.read().decode())


def universe(n=TOP_N):
    tick = get_json("/ticker/24hr")
    rows = []
    for t in tick:
        s = t["symbol"]
        if not s.endswith("USDT") or LEVERAGED.search(s):
            continue
        base = s[:-4]
        if base in STABLE or STOCK_B.match(base):
            continue
        try:
            qv = float(t["quoteVolume"])
            pr = float(t["lastPrice"])
        except (KeyError, ValueError):
            continue
        if qv <= 0 or pr <= 0:
            continue
        rows.append((qv, s))
    rows.sort(reverse=True)
    return [s for _, s in rows[:n]]


# ------------------------------------------------------------ stop-loss

def apply_stop(close, low, high, pos, sl):
    """Stop-loss bilan pozitsiya: stop tegsa chiqadi, signal 0 bo'lguncha qayta kirmaydi."""
    out = np.zeros_like(pos, dtype=float)
    entry = None
    side = 0.0
    blocked = False
    for i in range(len(pos)):
        sig = pos[i]
        if side != 0:
            hit = (low[i] <= entry * (1 - sl)) if side > 0 else (high[i] >= entry * (1 + sl))
            if hit:
                side = 0.0
                entry = None
                blocked = True
        if sig == 0:
            blocked = False
            side = 0.0
            entry = None
        elif not blocked and side == 0:
            side = sig
            entry = close[i]
        if blocked:
            out[i] = 0.0
        elif side != 0:
            out[i] = side
    return out


CACHE = pathlib.Path(__file__).resolve().parent / ".cache"


def fetch_cached(symbol, tf, start, end):
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"{symbol}_{tf}_{start // 86_400_000}.npy"
    if f.exists():
        return np.load(f)
    bars, _, _ = L.fetch_klines(symbol, tf, start, end)
    np.save(f, bars)
    return bars


def mean_series(series):
    """Teng vaznli portfel: seriyalarni eng qisqasiga tekislab o'rtacha oladi."""
    m = min(len(s) for s in series)
    return np.vstack([np.asarray(s, dtype=float)[-m:] for s in series]).mean(axis=0)


# ------------------------------------------------------------ metrikalar

def metrics(equity_ret, bars_per_year, label=""):
    ret = np.asarray(equity_ret, dtype=float)
    if len(ret) == 0:
        return {}
    eq = np.cumprod(1 + ret)
    years = len(ret) / bars_per_year
    total = float(eq[-1] - 1)
    cagr = float(eq[-1] ** (1 / years) - 1) if years > 0 and eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(eq)
    dd = float(np.max(1 - eq / peak))
    sd = ret.std()
    sharpe = float(ret.mean() / sd * math.sqrt(bars_per_year)) if sd > 0 else 0.0
    downside = ret[ret < 0]
    sortino = (float(ret.mean() / downside.std() * math.sqrt(bars_per_year))
               if len(downside) > 1 and downside.std() > 0 else 0.0)
    return {"label": label, "total_return": total, "cagr": cagr, "max_dd": dd,
            "sharpe": sharpe, "sortino": sortino, "years": years,
            "final_equity_100": START_CAPITAL * float(eq[-1])}


def strat_returns(close, pos, bars_per_year):
    pos = np.nan_to_num(np.asarray(pos, dtype=float))
    ret = L.pct_change(close)
    dpos = np.abs(np.diff(pos, prepend=0.0))
    s = np.roll(pos, 1) * ret - dpos * L.COST
    s[0] = -dpos[0] * L.COST
    return s, float(dpos.sum() * L.COST)


def trades_of(pos):
    pos = np.nan_to_num(np.asarray(pos, dtype=float))
    n, i = 0, 0
    while i < len(pos):
        if pos[i] != 0:
            n += 1
            sign = pos[i]
            while i + 1 < len(pos) and pos[i + 1] == sign:
                i += 1
        i += 1
    return n


def portfolio_permutation(data, syms, fn, sl, tf, n=200, seed=5):
    """Portfel darajasida permutatsiya: barcha juftliklar bir xil siljiladi."""
    rets, poss = [], []
    for s in syms:
        bars = data[s][tf]
        pos = np.nan_to_num(fn(bars))
        if sl:
            pos = apply_stop(bars[:, 3], bars[:, 2], bars[:, 1], pos, sl)
        rets.append(L.pct_change(bars[:, 3]))
        poss.append(pos)
    m = min(len(r) for r in rets)
    R = np.array([r[-m:] for r in rets])
    P = np.array([p[-m:] for p in poss])

    def total(P_):
        d = np.abs(np.diff(P_, axis=1, prepend=0.0))
        strat = np.roll(P_, 1, axis=1) * R - d * L.COST
        strat[:, 0] -= d[:, 0] * L.COST
        return float(np.prod(1 + strat.mean(axis=0)) - 1)

    actual = total(P)
    rng = np.random.default_rng(seed)
    dist = np.array([total(np.roll(P, int(rng.integers(1, m)), axis=1)) for _ in range(n)])
    return actual, float(np.mean(dist >= actual))


def block_bootstrap(ret, days=252, paths=5000, block=21, seed=11):
    """1 yillik natija taqsimoti ($100 dan) — blok-bootstrap."""
    rng = np.random.default_rng(seed)
    r = np.asarray(ret, dtype=float)
    if len(r) < block * 2:
        return None
    nb = int(np.ceil(days / block))
    starts_max = len(r) - block
    finals = np.empty(paths)
    for p in range(paths):
        picks = rng.integers(0, starts_max, nb)
        sample = np.concatenate([r[s:s + block] for s in picks])[:days]
        finals[p] = START_CAPITAL * float(np.prod(1 + sample))
    q = np.percentile(finals, [5, 25, 50, 75, 95])
    return {"p5": float(q[0]), "p25": float(q[1]), "median": float(q[2]),
            "p75": float(q[3]), "p95": float(q[4]),
            "prob_loss": float(np.mean(finals < START_CAPITAL))}


# ------------------------------------------------------------ main

def main():
    t0 = time.time()
    out = {"start_capital": START_CAPITAL, "fee_per_side": L.FEE, "slippage": L.SLIP}
    syms = universe()
    print("juftliklar:", ", ".join(syms), flush=True)
    now = int(time.time() * 1000)
    windows = {"1h": now - 2 * 365 * L.DAY, "1d": now - 6 * 365 * L.DAY}

    data, dropped = {}, {}
    for s in syms:
        data[s] = {}
        for tf, start in windows.items():
            bars = fetch_cached(s, tf, start, now)
            data[s][tf] = bars
            print(f"  {s} {tf}: {len(bars)} bar", flush=True)

    # minimal tarixga ega bo'lmagan juftliklar chiqariladi
    for tf in windows:
        dropped[tf] = [s for s in syms if len(data[s][tf]) < MIN_BARS[tf]]
    kept = [s for s in syms if all(s not in dropped[tf] for tf in windows)]
    # umumiy oyna: barcha juftliklar mavjud bo'lgan eng kech boshlanish
    for tf in windows:
        start_ts = max(data[s][tf][0, 4] for s in kept)
        for s in kept:
            data[s][tf] = data[s][tf][data[s][tf][:, 4] >= start_ts]
    syms = kept
    out["universe"] = syms
    out["dropped"] = dropped

    out.update({"bars": {tf: len(data[syms[0]][tf]) for tf in windows},
                "window": {tf: {"from": int(data[syms[0]][tf][0, 4]), "to": now} for tf in windows},
                "pairs": {}, "portfolio": {}, "risk_managed": {}, "bootstrap": {}})

    bpy = {"1h": YEAR_1H, "1d": 365}
    for tf in ("1h", "1d"):
        strats = L.SHORT if tf == "1h" else L.LONG
        per_strat = {name: [] for name, _ in strats}
        for s in syms:
            bars = data[s][tf]
            close, high, low = bars[:, 3], bars[:, 1], bars[:, 2]
            out["pairs"].setdefault(tf, {}).setdefault(s, {})
            for name, fn in strats:
                pos = np.nan_to_num(fn(bars))
                ret, fees = strat_returns(close, pos, bpy[tf])
                m = metrics(ret, bpy[tf])
                m.update({"fees_paid_pct": 100 * fees, "trades": trades_of(pos)})
                out["pairs"][tf][s][name] = m
                per_strat[name].append(ret)
        # portfel: teng vaznli o'rtacha
        for name, _ in strats:
            port = mean_series(per_strat[name])
            m = metrics(port, bpy[tf])
            m["fees_paid_pct"] = float(np.mean([out["pairs"][tf][s][name]["fees_paid_pct"] for s in syms]))
            m["trades"] = int(np.mean([out["pairs"][tf][s][name]["trades"] for s in syms]))
            m["positive_pairs_pct"] = float(100 * np.mean(
                [out["pairs"][tf][s][name]["total_return"] > 0 for s in syms]))
            split = int(len(port) * 0.7)
            m["is_return"] = metrics(port[:split], bpy[tf])["total_return"]
            m["oos_return"] = metrics(port[split:], bpy[tf])["total_return"]
            out["portfolio"].setdefault(tf, {})[name] = m
            print(f"{tf} PORTFEL {name:<30} {100*m['total_return']:+8.1f}%  "
                  f"DD {100*m['max_dd']:5.1f}%  Sharpe {m['sharpe']:5.2f}  "
                  f"foyda juftlik {m['positive_pairs_pct']:4.0f}%", flush=True)

    # stop-loss varianti (kunlik, long-only sxemalar)
    sl_grid = (0.05, 0.10, 0.15)
    for sl in sl_grid:
        key = f"SL_{int(sl*100)}"
        per = []
        for name, fn in L.LONG:
            rets = []
            for s in syms:
                bars = data[s]["1d"]
                pos = np.nan_to_num(fn(bars))
                pos_sl = apply_stop(bars[:, 3], bars[:, 2], bars[:, 1], pos, sl)
                r, _ = strat_returns(bars[:, 3], pos_sl, 365)
                rets.append(r)
            port = mean_series(rets)
            m = metrics(port, 365)
            m["trades"] = int(np.mean([trades_of(apply_stop(data[s]["1d"][:, 3], data[s]["1d"][:, 2],
                                                         data[s]["1d"][:, 1], np.nan_to_num(fn(data[s]["1d"])), sl))
                                       for s in syms]))
            split = int(len(port) * 0.7)
            m["is_return"] = metrics(port[:split], 365)["total_return"]
            m["oos_return"] = metrics(port[split:], 365)["total_return"]
            out["risk_managed"].setdefault(key, {})[name] = m
            per.append((name, m))
        for name, m in per:
            print(f"  {key} {name:<30} {100*m['total_return']:+8.1f}%  DD {100*m['max_dd']:5.1f}%",
                  flush=True)

    # tanlov: uch daraja — A qat'iy, B o'rtacha, C kuzatuv
    pool = []
    for tf in ("1h", "1d"):
        for name, m in out["portfolio"][tf].items():
            pool.append({"tf": tf, "kind": "base", "strategy": name, **m})
    for key, d in out["risk_managed"].items():
        for name, m in d.items():
            pool.append({"tf": "1d", "kind": key, "strategy": name, **m})

    def tier(m):
        if m["total_return"] <= 0:
            return None
        if m["max_dd"] < 0.25 and m["oos_return"] > 0 and m["sharpe"] > 0.5:
            return "A"
        if m["max_dd"] < 0.40 and m["oos_return"] > 0:
            return "B"
        if m["max_dd"] < 0.50:
            return "C"
        return None

    for m in pool:
        m["tier"] = tier(m)
    out["selection"] = {
        "n_portfolio_tests": len(pool),
        "bonferroni_alpha": 0.05 / max(len(pool), 1),
        "tier_A": [m for m in pool if m["tier"] == "A"],
        "tier_B": [m for m in pool if m["tier"] == "B"],
        "tier_C": [m for m in pool if m["tier"] == "C"],
        "pool": pool,
    }
    selected = out["selection"]["tier_A"] or out["selection"]["tier_B"] or []

    # bootstrap: eng yaxshi tanlangan portfel uchun
    cand = selected or [m for m in pool if m["total_return"] > 0]
    best = max(cand, key=lambda x: x["total_return"] / max(x["max_dd"], 1e-9)) if cand else None
    if best:
        tf, name = best["tf"], best["strategy"]
        sl = (int(best["kind"].split("_")[1]) / 100.0) if best["kind"].startswith("SL_") else None
        strats = dict(L.SHORT if tf == "1h" else L.LONG)
        rets = []
        for s in syms:
            bars = data[s][tf]
            pos = np.nan_to_num(strats[name](bars))
            if sl:
                pos = apply_stop(bars[:, 3], bars[:, 2], bars[:, 1], pos, sl)
            r, _ = strat_returns(bars[:, 3], pos, bpy[tf])
            rets.append(r)
        port = mean_series(rets)
        out["bootstrap"] = {"strategy": name, "tf": tf, "kind": best["kind"],
                            "one_year_from_100": block_bootstrap(port)}
        print("bootstrap:", out["bootstrap"], flush=True)

    # portfel darajasidagi permutatsiya (faqat musbat natijalilar uchun)
    for m in pool:
        if m["total_return"] <= 0:
            m["perm_p"] = None
            continue
        fn = dict(L.SHORT if m["tf"] == "1h" else L.LONG)[m["strategy"]]
        sl = (int(m["kind"].split("_")[1]) / 100.0) if m["kind"].startswith("SL_") else None
        _, pv = portfolio_permutation(data, syms, fn, sl, m["tf"])
        m["perm_p"] = pv
        print(f"perm {m['kind']:<6} {m['tf']} {m['strategy'][:26]:<26} p={pv:.3f}", flush=True)

    out["elapsed_sec"] = round(time.time() - t0, 1)
    path = pathlib.Path(__file__).resolve().parent / "portfolio_results.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("yozildi:", path, f"({out['elapsed_sec']} s)")


if __name__ == "__main__":
    main()

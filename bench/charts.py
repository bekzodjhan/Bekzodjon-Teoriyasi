#!/usr/bin/env python3
"""Charts for the benchmark report. Reads results/results.json, writes figures/*.png.

    python3 -m bench.charts
"""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
FIG = RES / "figures"

COLORS = {"float64": "#444444", "float32": "#E4572E", "bzt32": "#6D5EFC",
          "posit32": "#2E9E4F", "posit16": "#C7A008"}
MARK = {"float64": "o", "float32": "s", "bzt32": "D", "posit32": "^", "posit16": "v"}


def fig_a_residual(d):
    by = {}
    for r in d["task_a"]["probability"]:
        by.setdefault(r["format"], []).append((r["one_minus_p_exact"], r["residual_rel_err"]))
    plt.figure(figsize=(7.2, 4.4))
    for f, pts in by.items():
        pts.sort()
        x = [max(p[0], 1e-18) for p in pts]
        y = [max(p[1], 1e-18) for p in pts]
        plt.loglog(x, y, marker=MARK[f], color=COLORS[f], label=f, lw=1.6, ms=4)
    plt.axhline(1.0, color="#999", ls=":", lw=1)
    plt.xlabel("residual 1 - p  (exact)")
    plt.ylabel("relative error of stored 1 - p")
    plt.title("A1 — preserving the residual of a probability near 1")
    plt.grid(True, which="both", alpha=0.25)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG / "fig_a_residual.png", dpi=170)
    plt.close()


def fig_a_ce(d):
    ce = {k: v for k, v in d["task_a"]["cross_entropy"].items() if not k.startswith("_")}
    names = list(ce)
    vals = [max(ce[n]["rel_err"], 1e-16) for n in names]
    plt.figure(figsize=(6.4, 3.4))
    bars = plt.bar(names, vals, color=[COLORS[n] for n in names])
    plt.yscale("log")
    plt.ylabel("relative error of accumulated loss")
    plt.title("A3 — cross-entropy accumulated with p -> 1")
    for b, v, n in zip(bars, vals, names):
        plt.text(b.get_x() + b.get_width() / 2, v, f"{v:.1e}\n({ce[n]['steps']:,} steps)",
                 ha="center", va="bottom", fontsize=7)
    plt.ylim(top=max(vals) * 30)
    plt.tight_layout()
    plt.savefig(FIG / "fig_a_cross_entropy.png", dpi=170)
    plt.close()


def fig_b_tradeoff(d):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.0))
    for ax, mode in zip(axes, ("raw", "delta")):
        rows = d["task_b"][mode]["pos_x_km"]
        for f, s in rows.items():
            ax.scatter(s["bytes_per_value"], max(s["max_abs"], 1e-16), s=70,
                       color=COLORS[f], marker=MARK[f], label=f)
            ax.annotate(f, (s["bytes_per_value"], max(s["max_abs"], 1e-16)),
                        textcoords="offset points", xytext=(6, 4), fontsize=7)
        ax.set_xlabel("bytes per value (incl. block header)")
        ax.set_ylabel("max absolute error, km")
        ax.set_yscale("log")
        ax.grid(True, which="both", alpha=0.25)
        ax.set_title(f"B — orbit channel pos_x ({mode})")
    axes[0].legend(fontsize=7)
    plt.tight_layout()
    plt.savefig(FIG / "fig_b_rate_distortion.png", dpi=170)
    plt.close()


def fig_c_margin(d):
    rows = d["task_c"]["endpoint_margin"]
    by = {}
    for r in rows:
        by.setdefault(r["format"], []).append((r["margin_exact"], r["margin_rel_err"]))
    plt.figure(figsize=(7.0, 4.2))
    for f, pts in by.items():
        pts.sort()
        x = [p[0] for p in pts]
        y = [max(p[1], 1e-18) for p in pts]
        plt.loglog(x, y, marker=MARK[f], color=COLORS[f], label=f, lw=1.6, ms=5)
    plt.gca().invert_xaxis()
    plt.xlabel("remaining margin 1 - x  (exact)")
    plt.ylabel("relative error of the stored margin")
    plt.title("C2 — how precisely the distance to a boundary survives")
    plt.grid(True, which="both", alpha=0.25)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG / "fig_c_margin.png", dpi=170)
    plt.close()


def fig_speed_memory(d):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8))
    sp = d["speed"]
    names = list(sp)
    vals = [sp[n]["values_per_second"] for n in names]
    axes[0].bar(names, vals, color=[COLORS[n] for n in names])
    axes[0].set_yscale("log")
    axes[0].set_ylabel("round-trips per second")
    axes[0].set_title("Throughput (Python reference implementations)")
    for i, v in enumerate(vals):
        axes[0].text(i, v, f"{v:,.0f}", ha="center", va="bottom", fontsize=7)
    axes[0].tick_params(axis="x", labelrotation=20)

    mem = d["memory"]
    names = list(mem)
    vals = [mem[n]["total_gib"] for n in names]
    axes[1].bar(names, vals, color=[COLORS[n] for n in names])
    axes[1].set_ylabel("GiB for 1M agents x 64 states")
    axes[1].set_title("State memory footprint (measured bytes/value)")
    for i, v in enumerate(vals):
        axes[1].text(i, v, f"{v:.2f}", ha="center", va="bottom", fontsize=7)
    axes[1].tick_params(axis="x", labelrotation=20)
    plt.tight_layout()
    plt.savefig(FIG / "fig_speed_memory.png", dpi=170)
    plt.close()


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    d = json.loads((RES / "results.json").read_text(encoding="utf-8"))
    fig_a_residual(d)
    fig_a_ce(d)
    fig_b_tradeoff(d)
    fig_c_margin(d)
    fig_speed_memory(d)
    print("figures:", sorted(p.name for p in FIG.glob("*.png")))


if __name__ == "__main__":
    main()

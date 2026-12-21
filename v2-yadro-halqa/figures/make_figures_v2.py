"""8-bob rasmlarini yangi polosali kodek bilan qayta chizish."""

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from bzt2 import band  # noqa: E402

INK = "#1A1A1A"
BRAND = "#3B3399"
GOLD = "#B8860B"
GRID = "#C9C9D6"


def error_figure(path):
    exponents = np.arange(-32, 32, 0.25)
    values = 10.0 ** exponents
    errs = [band.relative_error(v) for v in values]
    bounds = []
    for e in exponents:
        idx = band.band_of(int(math.floor(e)))
        bounds.append(5.0 / (2 ** band.bits_of(idx)))

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=150)
    ax.plot(values, errs, color=BRAND, lw=1.0, label="oʻlchangan xatolik")
    ax.plot(values, bounds, color=GOLD, lw=1.4, ls="--", label="polosa chegarasi 5/2^b")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("son qiymati")
    ax.set_ylabel("nisbiy xatolik")
    ax.grid(True, which="major", color=GRID, lw=0.4)
    ax.legend(frameon=False, fontsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def dial_figure(path):
    constants = [
        ("Planck", 1.616e-35, -35),
        ("proton", 8.414e-16, -16),
        ("atom", 1.06e-10, -10),
        ("odam", 1.75, 0),
        ("Yer", 6.371e6, 6),
        ("1 AU", 1.496e11, 11),
        ("yorugʻlik yili", 9.461e15, 15),
        ("parsek", 3.086e16, 16),
        ("Somon yoʻli", 9.5e20, 20),
        ("olam", 4.4e26, 26),
    ]
    fig = plt.figure(figsize=(5.6, 5.6), dpi=150)
    ax = fig.add_subplot(111, projection="polar")
    for radius in (1, 2, 3, 4, 5, 6):
        ax.plot(np.linspace(0, 2 * math.pi, 400), [radius] * 400, color=GRID, lw=0.5)
    for name, value, _e in constants:
        code = band.encode(value)
        idx = band.band_of(code[1]) + 1
        mantissa = float(code[2]) / (2 ** band.bits_of(idx - 1))
        theta = 2 * math.pi * mantissa
        ax.plot([theta], [idx], "o", color=BRAND, ms=5)
        ax.annotate(name, (theta, idx), textcoords="offset points", xytext=(6, 4), fontsize=7, color=INK)
    ax.set_yticklabels([])
    ax.set_rlabel_position(90)
    ax.grid(color=GRID, lw=0.4)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    error_figure(os.path.join(HERE, "fig08_error.png"))
    dial_figure(os.path.join(HERE, "fig02_dial.png"))
    print("figures updated")


if __name__ == "__main__":
    main()

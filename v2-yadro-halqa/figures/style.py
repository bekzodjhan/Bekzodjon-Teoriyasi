"""Umumiy uslub: kosmik fon, oltin/koʻk halqalar, panellar."""

import math
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

BG0 = "#04050C"
BG1 = "#0B1226"
GOLD = "#E0B457"
BLUE = "#4C8DFF"
CYAN = "#5FD3F3"
WHITE = "#F4F0E6"
GREY = "#9AA3BA"
PANEL = "#0A0F1E"


def cosmic(ax, w, h, seed=5, stars=420):
    c0 = np.array(matplotlib.colors.to_rgb(BG0))
    c1 = np.array(matplotlib.colors.to_rgb(BG1))
    t = np.linspace(0, 1, 128).reshape(-1, 1)
    grad = np.zeros((128, 128, 3))
    for i in range(3):
        grad[:, :, i] = c0[i] + (c1[i] - c0[i]) * t
    ax.imshow(grad, extent=(0, w, 0, h), origin="lower", aspect="auto", zorder=0)
    rnd = random.Random(seed)
    for _ in range(stars):
        ax.plot([rnd.uniform(0, w)], [rnd.uniform(0, h)], "o", color=WHITE,
                ms=rnd.uniform(0.15, 1.0), alpha=rnd.uniform(0.10, 0.65), zorder=1)


def panel(ax, x, y, w, h, title, lines, accent=GOLD, fs=9.0, step=0.26):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor=PANEL, edgecolor=accent, lw=1.0, alpha=0.95, zorder=4))
    ax.text(x + w / 2, y + h - 0.18, title, color=accent, ha="center", va="center",
            fontsize=fs * 1.2, fontweight="bold", zorder=5)
    ty = y + h - 0.42
    for line in lines:
        ax.text(x + 0.12, ty, line, color=WHITE, ha="left", va="top", fontsize=fs, zorder=5)
        ty -= step


def ring_stage(ax, cx, cy, r, stage):
    ticks = [10, 16, 24, 32, 40][stage - 1]
    rings = [1, 2, 3, 4, 6][stage - 1]
    for k in range(1, rings + 1):
        ax.add_patch(Circle((cx, cy), r * k / rings, fill=False, lw=1.0,
                            color=GOLD if k % 2 else BLUE, alpha=0.85, zorder=3))
    for k in range(ticks):
        ang = 2 * math.pi * k / ticks
        r0 = r * (0.94 if stage < 3 else 0.86)
        ax.plot([cx + r0 * math.cos(ang), cx + r * math.cos(ang)],
                [cy + r0 * math.sin(ang), cy + r * math.sin(ang)],
                color=GOLD if stage < 4 else CYAN, lw=0.6, alpha=0.7, zorder=3)
    if stage >= 2:
        for k in range(12):
            ang = 2 * math.pi * k / 12
            ax.plot([cx + r * 1.02 * math.cos(ang), cx + r * 1.12 * math.cos(ang)],
                    [cy + r * 1.02 * math.sin(ang), cy + r * 1.12 * math.sin(ang)],
                    color=GOLD, lw=0.8, alpha=0.8, zorder=3)
    if stage >= 4:
        for k in range(6):
            ang = 2 * math.pi * k / 6 + 0.3
            ax.plot([cx], [cy], color=CYAN, lw=0.4, alpha=0.35, zorder=2)
            ax.plot([cx + r * 1.18 * math.cos(ang)], [cy + r * 1.18 * math.sin(ang)],
                    "o", color=CYAN, ms=2.2, alpha=0.8, zorder=3)
    if stage == 5:
        for k in range(3):
            ax.add_patch(Circle((cx, cy), r * (1.20 + 0.12 * k), fill=False, lw=0.6,
                                color=GOLD, alpha=0.35 - 0.08 * k, ls=(0, (3, 4)), zorder=2))
    ax.add_patch(Circle((cx, cy), r * 0.12, facecolor="#111C36", edgecolor=GOLD, lw=1.0, zorder=4))
    ax.plot([cx], [cy], "o", color=GOLD, ms=r * 4, zorder=5)


def figure(w, h, dpi=200, seed=5):
    fig, ax = plt.subplots(figsize=(w, h), dpi=dpi)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    cosmic(ax, w, h, seed=seed)
    return fig, ax

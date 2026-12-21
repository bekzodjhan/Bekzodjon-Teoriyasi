"""Siferblat infografikasi: yadro, halqalar, darajalar (kitob va muqova)."""

import math
import os
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

BG0 = "#04050C"
BG1 = "#0C1226"
GOLD = "#E0B457"
BLUE = "#4C8DFF"
CYAN = "#5FD3F3"
WHITE = "#F2EEE3"
GREY = "#9AA3BA"
PANEL = "#0B1020"


def cosmic(ax, w, h, seed=4):
    g = np.linspace(0, 1, 256).reshape(-1, 1)
    grad = np.zeros((256, 256, 3))
    c0 = np.array(matplotlib.colors.to_rgb(BG0))
    c1 = np.array(matplotlib.colors.to_rgb(BG1))
    for i in range(3):
        grad[:, :, i] = (c0[i] + (c1[i] - c0[i]) * (1 - g)) * np.ones((1, 256))
    ax.imshow(grad, extent=(0, w, 0, h), origin="lower", aspect="auto", zorder=0)
    rnd = random.Random(seed)
    for _ in range(260):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        s = rnd.uniform(0.15, 1.1)
        ax.plot([x], [y], "o", color=WHITE, ms=s, alpha=rnd.uniform(0.15, 0.7), zorder=1)


def dial(ax, cx, cy, R, show_ring_labels=True, lw=1.1):
    for k in range(1, 6):
        ax.add_patch(Circle((cx, cy), R * k / 5.0, fill=False, lw=lw,
                            color=GOLD if k % 2 else BLUE, alpha=0.85, zorder=3))
    for k in range(12):
        ang = 2 * math.pi * k / 12
        ax.plot([cx, cx + R * 1.06 * math.cos(ang)], [cy, cy + R * 1.06 * math.sin(ang)],
                color=GOLD, lw=0.6, alpha=0.45, zorder=2)
    ax.add_patch(Circle((cx, cy), R * 0.13, facecolor="#101A33", edgecolor=GOLD, lw=1.2, zorder=4))
    ax.text(cx, cy, "0", color=GOLD, ha="center", va="center", fontsize=R * 7, fontweight="bold", zorder=5)
    if not show_ring_labels:
        return
    rings = [(1, "0.9"), (2, "0.99"), (3, "0.999"), (4, "0.9999"), (5, "0.99999")]
    for k, text in rings:
        ax.text(cx, cy + R * k / 5.0 + R * 0.035, text, color=WHITE, ha="center", va="bottom",
                fontsize=R * 2.6, zorder=6)
    for deg, text in ((90, "100"), (0, "10"), (180, "10")):
        ang = math.radians(deg)
        ax.text(cx + R * 1.22 * math.cos(ang), cy + R * 1.22 * math.sin(ang), text,
                color=GOLD, ha="center", va="center", fontsize=R * 3.0, fontweight="bold", zorder=6)


def panel(ax, x, y, w, h, title, lines, fs=10.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor=PANEL, edgecolor=GOLD, lw=0.9, alpha=0.96, zorder=4))
    ax.text(x + w / 2, y + h - 0.22, title, color=GOLD, ha="center", va="center",
            fontsize=fs * 1.15, fontweight="bold", zorder=5)
    ty = y + h - 0.52
    for line in lines:
        ax.text(x + 0.14, ty, line, color=WHITE, ha="left", va="top", fontsize=fs, zorder=5)
        ty -= 0.34


def full_page(path):
    W, H = 6.9, 10.0
    fig, ax = plt.subplots(figsize=(W, H), dpi=200)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    cosmic(ax, W, H)

    ax.text(W / 2, 9.55, "SIFERBLAT", color=GOLD, ha="center", va="center", fontsize=32, fontweight="bold")
    ax.text(W / 2, 9.18, "Yadro va halqalar: bir qarashda qanday oʻqiladi",
            color=WHITE, ha="center", va="center", fontsize=12)
    ax.plot([W * 0.16, W * 0.84], [8.98, 8.98], color=GOLD, lw=0.9)

    dial(ax, W / 2, 7.42, 1.24)

    panel(ax, 0.22, 4.48, 3.15, 1.40, "Ichki darajalar (100 ichida)",
          ["10 — birinchi chiziq", "20, 30 … har 10 birlik — yangi chiziq",
           "100 — ichki aylana toʻliq boʻladi"])
    panel(ax, 3.53, 4.48, 3.15, 1.40, "Yuzlikdan keyin",
          ["100 — yangi tashqi halqa ochiladi", "1000 — tashqi uzun chiziq",
           "10ⁿ — har daraja yangi halqa"])

    ax.text(W / 2, 6.06, "Tashqi halqalar: 10³ · 10⁶ · 10⁹ · 10¹² · 10¹⁵ — har biri yangi qatlam",
            color=CYAN, ha="center", va="center", fontsize=9.4, zorder=5)
    ax.add_patch(FancyBboxPatch((0.22, 1.45), 6.46, 2.75, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor=PANEL, edgecolor=BLUE, lw=1.1, alpha=0.96, zorder=4))
    ax.text(W / 2, 3.98, "QANDAY OʻQILADI — 5 QADAM", color=BLUE, ha="center", va="center",
            fontsize=12.5, fontweight="bold", zorder=5)
    steps = [
        "1. Markazda yadro — 0. Son shu yerdan boshlanadi.",
        "2. Har halqa 10 barobar aniqlik qoʻshadi: 0.9 → 0.99 → 0.999.",
        "3. Son 1 ga yetsa, 1 ning oʻzi yangi yadro boʻladi.",
        "4. 100 halqa toʻlganda tashqi halqa ochiladi: 10³, 10⁶, 10⁹ …",
        "5. Cheksizlik yoʻq — faqat halqa qoʻshiladi.",
    ]
    ty = 3.56
    for s in steps:
        ax.text(0.42, ty, s, color=WHITE, ha="left", va="center", fontsize=10.6, zorder=5)
        ty -= 0.42

    ax.text(W / 2, 1.18, "Har halqa — bitta aniqlashtirish.", color=GOLD, ha="center",
            va="center", fontsize=15, fontweight="bold")
    ax.text(W / 2, 0.76, "Son chegaraga qanchalik yaqin boʻlsa, shunchalik aniq yoziladi.",
            color=GREY, ha="center", va="center", fontsize=10)
    ax.text(W / 2, 0.40, "BZT-R · 2026", color=GREY, ha="center", va="center", fontsize=8)

    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def cover(path):
    W, H = 3.32, 4.72
    fig, ax = plt.subplots(figsize=(W, H), dpi=230)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    cosmic(ax, W, H, seed=9)

    ax.text(W / 2, H - 0.34, "BEKZODJON", color=WHITE, ha="center", va="center",
            fontsize=17, fontweight="bold")
    ax.text(W / 2, H - 0.58, "THEORY", color=GOLD, ha="center", va="center",
            fontsize=11.5, fontweight="bold")
    ax.plot([W * 0.26, W * 0.74], [H - 0.70, H - 0.70], color=GOLD, lw=0.7)
    ax.text(W / 2, H - 0.86, "Yadro · halqalar · 0 dan 1 gacha aniqlik",
            color=GREY, ha="center", va="center", fontsize=5.6)

    dial(ax, W / 2, H - 2.55, 1.05)

    ax.text(W / 2, 0.98, "Har halqa — bitta aniqlashtirish", color=GOLD, ha="center",
            va="center", fontsize=6.6, fontweight="bold")
    ax.text(W / 2, 0.62, "Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli", color=WHITE,
            ha="center", va="center", fontsize=6.6)
    ax.text(W / 2, 0.40, "Asosiy kitob · 2026", color=GREY, ha="center", va="center", fontsize=5.4)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


if __name__ == "__main__":
    full_page(os.path.join(HERE, "full_siferblat.png"))
    cover(os.path.join(HERE, "fig_r0_cover.png"))
    print("dial figures ready")

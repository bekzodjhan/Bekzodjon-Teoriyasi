"""Yadro-halqa rasmlari: siferblat, bitlar, xatolik, muqova."""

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

from bzt3 import ring  # noqa: E402

BG = "#07080F"
PANEL = "#141726"
GOLD = "#D9A94A"
BLUE = "#3E8BFF"
WHITE = "#F5F1E6"
GREY = "#9AA0B4"


def nucleus_figure(path):
    fig = plt.figure(figsize=(5.0, 5.0), dpi=170)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.94], projection="polar")
    ax.set_facecolor(BG)
    theta = np.linspace(0, 2 * math.pi, 400)
    for r in (1, 2, 3, 4):
        ax.plot(theta, [r] * 400, color=GOLD, lw=0.9, alpha=0.6)
    ax.plot([0], [0], "o", color=GOLD, ms=10)
    labels = [(1, math.radians(95), "0.99"), (2, math.radians(70), "0.999"),
              (3, math.radians(115), "0.9999"), (4, math.radians(45), "0.99999")]
    for r, ang, text in labels:
        ax.annotate(text, (ang, r), textcoords="offset points", xytext=(0, 6),
                    ha="center", fontsize=8, color=WHITE)
    samples = [(1, math.radians(210), "0.95"), (2, math.radians(250), "0.998"),
               (3, math.radians(300), "0.99987"), (4, math.radians(335), "0.999993")]
    for r, ang, text in samples:
        ax.plot([ang], [r], "o", color=BLUE, ms=5)
        ax.annotate(text, (ang, r), textcoords="offset points", xytext=(6, -10), fontsize=7, color=GREY)
    ax.annotate("yadro 0", (math.radians(20), 0.45), textcoords="offset points", xytext=(8, -3),
                fontsize=9, color=GOLD)
    ax.set_yticklabels([])
    ax.set_xticklabels([])
    ax.set_xticks([])
    ax.grid(False)
    ax.spines["polar"].set_visible(False)
    ax.set_ylim(0, 5.4)
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def bits_figure(path):
    rows = [{"ring": k, "ring_bits": 8 + 1 + 4 + math.ceil(max(0, 6 - 1 - k) * math.log2(10)),
             "fixed_bits": 27} for k in range(9)]
    x = [r["ring"] for r in rows]
    ring_bits = [r["ring_bits"] for r in rows]
    fixed_bits = [r["fixed_bits"] for r in rows]
    fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.bar([i - 0.2 for i in x], ring_bits, width=0.4, color=GOLD, label="yadro-halqa kodi")
    ax.bar([i + 0.2 for i in x], fixed_bits, width=0.4, color=BLUE, alpha=0.65, label="turgʻun nuqta (27 bit)")
    ax.set_xlabel("halqa raqami", color=GREY)
    ax.set_ylabel("bit / son", color=GREY)
    ax.set_xticks(x)
    ax.tick_params(colors=GREY)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GREY)
    leg = ax.legend(frameon=False, fontsize=8)
    for t in leg.get_texts():
        t.set_color(WHITE)
    ax.grid(axis="y", color="#2A2E44", lw=0.5)
    fig.tight_layout()
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def error_figure(path):
    dist = [10 ** (-k) for k in range(0, 10)]
    fixed = [5e-7] * len(dist)
    ring_err = [0.5 * 10 ** (-6) * d for d in dist]
    float_err = [max(abs(np.float32(1 - d) - (1 - d)), 6e-8) for d in dist]
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.loglog(dist, fixed, "--", color=BLUE, lw=1.4, label="turgʻun nuqta (p = 6)")
    ax.loglog(dist, float_err, "-.", color=GREY, lw=1.2, label="float32")
    ax.loglog(dist, ring_err, "-", color=GOLD, lw=1.8, label="yadro-halqa kodi")
    ax.set_xlabel("yadro chegarasigacha masofa (1 − f)", color=GREY)
    ax.set_ylabel("mutlaq xatolik", color=GREY)
    ax.invert_xaxis()
    ax.tick_params(colors=GREY)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GREY)
    leg = ax.legend(frameon=False, fontsize=8, loc="lower right")
    for t in leg.get_texts():
        t.set_color(WHITE)
    ax.grid(color="#2A2E44", lw=0.5)
    fig.tight_layout()
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def cover(path):
    fig, ax = plt.subplots(figsize=(3.32, 4.72), dpi=220)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    H = 4.72 / 3.32
    ax.set_xlim(0, 1)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")
    cx, cy = 0.5, H * 0.50
    for k in range(12):
        ax.add_patch(plt.Circle((cx, cy), 0.05 + k * 0.031, fill=False, lw=0.8,
                                color=GOLD if k % 3 else BLUE, alpha=0.85 - k * 0.05))
    for k in range(24):
        ang = 2 * math.pi * k / 24
        ax.plot([cx, cx + 0.36 * math.cos(ang)], [cy, cy + 0.36 * math.sin(ang)],
                color=GOLD, lw=0.4, alpha=0.35)
    ax.add_patch(plt.Circle((cx, cy), 0.035, color=GOLD))
    ax.text(0.5, H - 0.15, "BEKZODJON", color=WHITE, ha="center", fontsize=19, fontweight="bold")
    ax.text(0.5, H - 0.27, "THEORY", color=GOLD, ha="center", fontsize=13, fontweight="bold")
    ax.plot([0.28, 0.72], [H - 0.32, H - 0.32], color=GOLD, lw=0.8)
    ax.text(0.5, H - 0.39, "Yadro · halqalar · 0 dan 1 gacha aniqlik",
            color=GREY, ha="center", fontsize=6.6)
    ax.text(0.5, 0.30, "BZT-R · BZT-PACK · KVANT TILI", color=GOLD, ha="center", fontsize=6.2)
    ax.text(0.5, 0.22, "Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli", color=WHITE, ha="center", fontsize=7.4)
    ax.text(0.5, 0.15, "Asosiy kitob · 2026", color=GREY, ha="center", fontsize=6.0)
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    nucleus_figure(os.path.join(HERE, "fig_r1_nucleus.png"))
    bits_figure(os.path.join(HERE, "fig_r2_bits.png"))
    error_figure(os.path.join(HERE, "fig_r3_error.png"))
    cover(os.path.join(HERE, "fig_r0_cover.png"))
    print("ring figures ready")

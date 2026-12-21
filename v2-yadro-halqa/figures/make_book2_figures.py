"""2-kitob uchun muqova va shakl alifbosi rasmi."""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BG = "#07080F"
GOLD = "#D9A94A"
WHITE = "#F5F1E6"
GREY = "#9AA0B4"


def regular(n, r=1.0, rot=0.0, cx=0.0, cy=0.0):
    return [
        (cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n))
        for k in range(n)
    ]


def star(n, r=1.0, inner=0.45, rot=0.0, cx=0.0, cy=0.0):
    pts = []
    for k in range(2 * n):
        rad = r if k % 2 == 0 else r * inner
        ang = rot + math.pi * k / n
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return pts


def draw_shape(ax, digit, cx, cy, r=0.34):
    if digit == 0:
        ax.add_patch(plt.Circle((cx, cy), r, fill=False, lw=1.6, color=GOLD))
    elif digit == 1:
        ax.add_patch(Polygon(regular(3, r, math.pi / 2, cx, cy), fill=False, lw=1.6, color=GOLD))
    elif digit == 2:
        ax.add_patch(Polygon([(cx, cy + r), (cx + r, cy), (cx, cy - r), (cx - r, cy)], fill=False, lw=1.6, color=GOLD))
    elif digit == 3:
        ax.add_patch(Polygon(regular(4, r, math.pi / 4, cx, cy), fill=False, lw=1.6, color=GOLD))
    elif digit == 4:
        ax.add_patch(Polygon(regular(5, r, math.pi / 2, cx, cy), fill=False, lw=1.6, color=GOLD))
    elif digit == 5:
        ax.add_patch(Polygon(regular(6, r, 0.0, cx, cy), fill=False, lw=1.6, color=GOLD))
    elif digit == 6:
        ax.add_patch(Polygon(star(6, r, 0.5, math.pi / 2, cx, cy), fill=False, lw=1.4, color=GOLD))
    elif digit == 7:
        ax.add_patch(Polygon(star(7, r, 0.5, math.pi / 2, cx, cy), fill=False, lw=1.4, color=GOLD))
    elif digit == 8:
        theta = np.linspace(0, 2 * math.pi, 400)
        rad = r * (0.62 + 0.38 * np.abs(np.cos(4 * theta)))
        ax.plot(cx + rad * np.cos(theta), cy + rad * np.sin(theta), color=GOLD, lw=1.4)
    elif digit == 9:
        d = r * 0.45
        ax.add_patch(Polygon([(cx - r + d, cy - r + d), (cx + r + d, cy - r + d), (cx + r + d, cy + r + d), (cx - r + d, cy + r + d)],
                             fill=False, lw=1.4, color=GOLD))
        ax.add_patch(Polygon([(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)], fill=False, lw=1.4, color=GOLD))
        for a, b in [((cx - r, cy - r), (cx - r + d, cy - r + d)), ((cx + r, cy - r), (cx + r + d, cy - r + d)),
                     ((cx + r, cy + r), (cx + r + d, cy + r + d)), ((cx - r, cy + r), (cx - r + d, cy + r + d))]:
            ax.plot([a[0], b[0]], [a[1], b[1]], color=GOLD, lw=1.0)
    elif digit == 10:
        ax.add_patch(Polygon(regular(3, r, math.pi / 2, cx, cy), fill=False, lw=1.6, color=GOLD))
        ax.add_patch(Polygon(regular(3, r * 0.45, math.pi / 2, cx, cy), fill=False, lw=1.2, color=GOLD))
    elif digit == 11:
        ax.add_patch(Polygon(star(6, r, 0.5, math.pi / 2, cx, cy), fill=False, lw=1.4, color=GOLD))
        ax.add_patch(Polygon(star(6, r * 0.45, 0.5, math.pi / 2, cx, cy), fill=False, lw=1.1, color=GOLD))


def shapes_figure(path):
    fig, ax = plt.subplots(figsize=(7.0, 4.6), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    for digit in range(12):
        col, row = digit % 6, digit // 6
        cx, cy = col * 1.0, -row * 1.15
        draw_shape(ax, digit, cx, cy)
        ax.text(cx, cy - 0.62, str(digit), color=WHITE, ha="center", va="center", fontsize=10)
    ax.set_xlim(-0.75, 5.75)
    ax.set_ylim(-1.95, 0.75)
    ax.set_aspect("equal")
    ax.axis("off")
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
    cx, cy = 0.5, H * 0.52
    for k in range(14):
        ax.add_patch(plt.Circle((cx, cy), 0.045 + k * 0.028, fill=False, lw=0.7, color=GOLD, alpha=0.75 - k * 0.04))
    for k in range(12):
        ang = 2 * math.pi * k / 12
        ax.plot([cx, cx + 0.30 * math.cos(ang)], [cy, cy + 0.30 * math.sin(ang)], color=GOLD, lw=0.5, alpha=0.5)
    ax.add_patch(plt.Circle((cx, cy), 0.030, color=GOLD))
    ax.text(0.5, H - 0.16, "BEKZODJON", color=WHITE, ha="center", fontsize=19, fontweight="bold")
    ax.text(0.5, H - 0.28, "THEORY", color=GOLD, ha="center", fontsize=13, fontweight="bold")
    ax.plot([0.28, 0.72], [H - 0.33, H - 0.33], color=GOLD, lw=0.8)
    ax.text(0.5, H - 0.40, "Shakl alifbosi · cheksizliksiz oʻlchov · 10× siqish",
            color=GREY, ha="center", fontsize=6.4)
    ax.text(0.5, 0.30, "BZT-12 · BZT-GS · YGʻOABT · BZT-PACK", color=GOLD, ha="center", fontsize=6.2)
    ax.text(0.5, 0.22, "Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli", color=WHITE, ha="center", fontsize=7.6)
    ax.text(0.5, 0.15, "Asosiy kitob · 2026", color=GREY, ha="center", fontsize=6.0)
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    shapes_figure(os.path.join(HERE, "fig12_shapes.png"))
    cover(os.path.join(HERE, "fig00_cover2.png"))
    print("book2 figures ready")

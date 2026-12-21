"""Solishtirish bobining rasmlari: shkala zinapoyasi, profil, tarmoq."""

import math
import os
import random
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from style import BG0, BLUE, CYAN, GOLD, GREY, WHITE, figure  # noqa: E402


def ladder(path):
    W, H = 6.9, 2.6
    fig, ax = figure(W, H, seed=61)
    ax.text(W / 2, H - 0.22, "Kosmik shkala: 10⁻³⁵ … 10²⁷ (7.1)", color=GOLD, ha="center",
            va="center", fontsize=10, fontweight="bold")
    ax.plot([0.35, 6.55], [1.30, 1.30], color=GREY, lw=1.0)
    ax.annotate("", xy=(6.65, 1.30), xytext=(6.55, 1.30),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.0))
    marks = [(0.55, "10⁻³⁵", "Plank"), (1.60, "10⁻¹⁵", "proton"), (2.45, "10⁻¹⁰", "atom"),
             (3.30, "10⁰", "inson"), (4.15, "10⁷", "Yer"), (4.95, "10⁹", "yulduz"),
             (5.75, "10²¹", "galaktika"), (6.45, "10²⁷", "kainot")]
    for x, val, name in marks:
        ax.plot([x, x], [1.20, 1.40], color=GOLD, lw=1.0)
        ax.text(x, 1.52, val, color=WHITE, ha="center", va="bottom", fontsize=6.8)
        ax.text(x, 1.02, name, color=GREY, ha="center", va="top", fontsize=6.4)
    ax.add_patch(Circle((3.30, 1.88), 0.16, fill=False, color=GOLD, lw=1.0, zorder=4))
    ax.add_patch(Circle((3.30, 1.88), 0.10, fill=False, color=BLUE, lw=0.8, zorder=4))
    ax.plot([3.30], [1.88], "o", color=GOLD, ms=3, zorder=5)
    ax.text(3.30, 0.62, "yadro + halqalar shu shkalada ishlaydi", color=CYAN, ha="center",
            va="center", fontsize=7.0)
    ax.text(W / 2, 0.30, "BZT-R kattalikni emas, chegaraga yaqinlikni oʻlchaydi — shkala istalgancha katta boʻladi",
            color=GREY, ha="center", va="center", fontsize=6.8)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def profile(path):
    labels = ["chegara\naniqligi", "dinamik\ndiapazon", "bit\ntejamkorligi", "apparat\nsoddaligi", "xato\nkafolati"]
    data = {
        "BZT-R": [5, 3, 5, 4, 5],
        "posit": [4, 4, 4, 2, 3],
        "float32": [2, 5, 2, 3, 1],
        "turgʻun": [3, 1, 2, 5, 3],
    }
    colors = {"BZT-R": GOLD, "posit": CYAN, "float32": BLUE, "turgʻun": GREY}
    n = len(labels)
    ang = [2 * math.pi * i / n for i in range(n)] + [0]
    fig = plt.figure(figsize=(6.9, 3.9), dpi=200)
    fig.patch.set_facecolor(BG0)
    ax = fig.add_axes([0.14, 0.14, 0.72, 0.70], polar=True)
    ax.set_facecolor("#080C18")
    for name, vals in data.items():
        v = vals + [vals[0]]
        ax.plot(ang, v, color=colors[name], lw=1.6, label=name)
        ax.fill(ang, v, color=colors[name], alpha=0.10)
    ax.set_xticks(ang[:-1])
    ax.set_xticklabels(labels, color=WHITE, fontsize=7.0)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], color=GREY, fontsize=6)
    ax.set_ylim(0, 5.2)
    ax.grid(color="#243050", lw=0.6)
    ax.spines["polar"].set_color("#243050")
    leg = fig.legend(loc="lower center", bbox_to_anchor=(0.5, 0.02), ncol=4, frameon=False,
                     fontsize=8)
    for t in leg.get_texts():
        t.set_color(WHITE)
    fig.text(0.5, 0.93, "Besh mezon boʻyicha profil (9.3)", color=GOLD, ha="center",
             va="center", fontsize=10, fontweight="bold")
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def network(path):
    W, H = 6.9, 2.6
    fig, ax = figure(W, H, seed=73)
    ax.text(W / 2, H - 0.22, "Algoritm tarmogʻi: har tugun — bitta halqa (6.3)", color=GOLD,
            ha="center", va="center", fontsize=10, fontweight="bold")
    nodes = [(0.7, 1.30), (1.9, 1.75), (1.9, 0.85), (3.1, 1.30), (4.3, 1.75), (4.3, 0.85),
             (5.5, 1.30), (6.3, 1.30)]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 6), (5, 6), (6, 7)]
    for a, b in edges:
        ax.plot([nodes[a][0], nodes[b][0]], [nodes[a][1], nodes[b][1]], color=CYAN, lw=0.9,
                alpha=0.55, zorder=2)
    for i, (x, y) in enumerate(nodes):
        r = 0.11 if i in (0, 7) else 0.09
        ax.add_patch(Circle((x, y), r, facecolor="#0C1730",
                            edgecolor=GOLD if i in (0, 7) else CYAN, lw=1.0, zorder=4))
        ax.plot([x], [y], "o", color=CYAN, ms=2.6, zorder=5)
        ax.add_patch(Circle((x, y), r * 1.9, fill=False, color=CYAN, lw=0.5, alpha=0.25, zorder=3))
    ax.text(0.7, 0.95, "kirish", color=GREY, ha="center", va="top", fontsize=6.6)
    ax.text(6.3, 0.95, "chiqish", color=GREY, ha="center", va="top", fontsize=6.6)
    ax.text(W / 2, 0.30, "Har tugun bitta halqani biladi — shuning uchun kod kichik va tekshirish oson",
            color=GREY, ha="center", va="center", fontsize=6.8)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


if __name__ == "__main__":
    ladder(os.path.join(HERE, "fig_ch9_ladder.png"))
    profile(os.path.join(HERE, "fig_ch9_profile.png"))
    network(os.path.join(HERE, "fig_ch6_network.png"))
    print("compare figures ready")

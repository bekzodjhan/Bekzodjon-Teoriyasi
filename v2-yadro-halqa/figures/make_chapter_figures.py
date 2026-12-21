"""Har bob uchun rasmlar (yagona uslub)."""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrow, FancyBboxPatch  # noqa: E402

from style import (BG0, BLUE, CYAN, GOLD, GREY, PANEL, WHITE, cosmic,  # noqa: E402
                   figure, panel, ring_stage)


def stages(path):
    W, H = 6.9, 2.5
    fig, ax = figure(W, H, seed=31)
    stages = [
        ("0 – 1", "ichki aylana", "0.9 · 0.99 · 0.999"),
        ("1 – 2", "quyosh halqasi", "1.99 · 1.999"),
        ("10 – 100", "nur qatlami", "10 halqa · 4 bit"),
        ("10³ – 10⁶", "kosmik halqa", "yadro koʻpayadi"),
        ("10ⁿ", "cheksiz kengayish", "halqa qoʻshiladi"),
    ]
    for i, (title, sub, note) in enumerate(stages):
        cx = 0.85 + i * 1.32
        ring_stage(ax, cx, 1.55, 0.46, i + 1)
        ax.text(cx, 0.72, title, color=GOLD, ha="center", va="center", fontsize=9, fontweight="bold")
        ax.text(cx, 0.50, sub, color=WHITE, ha="center", va="center", fontsize=7)
        ax.text(cx, 0.30, note, color=GREY, ha="center", va="center", fontsize=6)
        if i < 4:
            ax.annotate("", xy=(cx + 0.55, 1.55), xytext=(cx + 0.42, 1.55),
                        arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.2))
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def intervals(path):
    W, H = 6.9, 2.7
    fig, ax = figure(W, H, seed=8)
    ax.text(W / 2, H - 0.24, "Halqalar — ichma-ich oraliqlar (2.1–2.3)", color=GOLD,
            ha="center", va="center", fontsize=10, fontweight="bold")
    rows = [("H₀ = [0.9, 0.99)", 0.10, 0.90, GOLD),
            ("H₁ = [0.99, 0.999)", 0.40, 0.90, BLUE),
            ("H₂ = [0.999, 0.9999)", 0.62, 0.90, GOLD),
            ("H₃ = [0.9999, 0.99999)", 0.78, 0.90, BLUE)]
    for i, (label, left, right, color) in enumerate(rows):
        y = 2.05 - i * 0.46
        ax.text(0.25, y, label, color=WHITE, ha="left", va="center", fontsize=7.4)
        ax.plot([1.95, 1.95 + 4.35 * right], [y, y], color="#2A3350", lw=1.0)
        ax.plot([1.95 + 4.35 * left, 1.95 + 4.35 * right], [y, y], color=color, lw=8,
                alpha=0.9, solid_capstyle="butt")
    ax.plot([1.95 + 4.35 * 0.90] * 2, [0.30, 2.32], color=GREY, lw=0.8, ls=":")
    ax.text(1.95 + 4.35 * 0.90, 0.18, "1 — yangi yadro", color=GREY, ha="center", va="center", fontsize=6.6)
    ax.text(1.95, 0.18, "0.9", color=GREY, ha="center", va="center", fontsize=6.6)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def transition(path):
    W, H = 6.9, 2.1
    fig, ax = figure(W, H, seed=12)
    ax.text(W / 2, H - 0.22, "Yadro almashinuvi (1.5-band, 2.5-qoida)", color=GOLD,
            ha="center", va="center", fontsize=10, fontweight="bold")
    boxes = [(0.6, "0.9999", "yadro 0 · halqa 3"),
             (2.7, "1.0000", "yadro 1 · tana 0"),
             (4.8, "1.9999", "yadro 1 · halqa 3")]
    for x, big, small in boxes:
        ax.add_patch(FancyBboxPatch((x, 0.55), 1.5, 0.95, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    facecolor=PANEL, edgecolor=GOLD, lw=1.0, zorder=4))
        ax.text(x + 0.75, 1.20, big, color=WHITE, ha="center", va="center", fontsize=13, zorder=5)
        ax.text(x + 0.75, 0.82, small, color=GREY, ha="center", va="center", fontsize=7, zorder=5)
    for x0 in (2.10, 4.20):
        ax.annotate("", xy=(x0 + 0.60, 1.02), xytext=(x0 + 0.02, 1.02),
                    arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.6))
        ax.text(x0 + 0.31, 1.22, "+1", color=CYAN, ha="center", va="center", fontsize=7.5)
    ax.text(W / 2, 0.28, "Chegara oshganda yadro bittaga oshadi — halqa hisobi noldan boshlanadi",
            color=GREY, ha="center", va="center", fontsize=7.4)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def compare(path):
    W, H = 6.9, 2.9
    fig, ax = figure(W, H, seed=17)
    ax.text(W / 2, H - 0.26, "Bit/son: float, turgʻun nuqta, BZT-R (3.4)", color=GOLD,
            ha="center", va="center", fontsize=10, fontweight="bold")
    xs = [0, 1, 2, 3, 4, 5, 6]
    labels = ["float32", "float16", "turgʻun", "halqa 0", "halqa 2", "halqa 4", "halqa 6+"]
    vals = [32, 16, 27, 30, 23, 17, 13]
    colors = [BLUE, BLUE, GREY, GOLD, GOLD, GOLD, GOLD]
    for x, v, c in zip(xs, vals, colors):
        ax.add_patch(FancyBboxPatch((0.58 + x * 0.88, 0.80), 0.48, v * 0.032,
                                    facecolor=c, edgecolor="none", alpha=0.9, zorder=3))
        ax.text(0.58 + x * 0.88 + 0.24, 0.80 + v * 0.032 + 0.07, str(v), color=WHITE,
                ha="center", va="bottom", fontsize=7.5, zorder=4)
        ax.text(0.55 + x * 0.88 + 0.27, 0.50, labels[x], color=WHITE, ha="center", va="center",
                fontsize=6.6, zorder=4)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def pipeline(path):
    W, H = 6.9, 2.3
    fig, ax = figure(W, H, seed=23)
    ax.text(W / 2, H - 0.22, "Siqish quvuri: 4 bit + halqa + entropiya (4.3)", color=GOLD,
            ha="center", va="center", fontsize=10, fontweight="bold")
    steps = [("sonlar", "4.00 B"), ("4 bit", "0.50 B"), ("halqa", "0.43 B"),
             ("entropiya", "0.35 B"), ("1 TB →", "83 GB")]
    for i, (title, sub) in enumerate(steps):
        x = 0.35 + i * 1.30
        ax.add_patch(FancyBboxPatch((x, 0.70), 1.05, 0.80, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    facecolor=PANEL, edgecolor=GOLD if i < 4 else CYAN, lw=1.0, zorder=4))
        ax.text(x + 0.52, 1.26, title, color=WHITE, ha="center", va="center", fontsize=8.5, zorder=5)
        ax.text(x + 0.52, 0.92, sub, color=GOLD if i < 4 else CYAN, ha="center", va="center",
                fontsize=8.5, fontweight="bold", zorder=5)
        if i < 4:
            ax.annotate("", xy=(x + 1.28, 1.10), xytext=(x + 1.06, 1.10),
                        arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.2))
    ax.text(W / 2, 0.35, "Har qadam xatoni eʼlon qiladi: 12× kam hajm, 10–15 dB SNR",
            color=GREY, ha="center", va="center", fontsize=7.2)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def meas_tree(path):
    W, H = 6.9, 2.9
    fig, ax = figure(W, H, seed=29)
    ax.text(W / 2, H - 0.22, "Oʻlchov daraxti = halqalar (5.1)", color=GOLD, ha="center",
            va="center", fontsize=10, fontweight="bold")
    lvl1 = [W / 2 - 1.75, W / 2, W / 2 + 1.75]
    lvl2 = []
    for x in lvl1:
        lvl2 += [x - 0.46, x, x + 0.46]
    levels = [[W / 2], lvl1, lvl2]
    ys = [0.62, 1.32, 2.02]
    names = ["holat", "1-oʻlchov", "2-oʻlchov"]
    for i, (nodes, y) in enumerate(zip(levels, ys)):
        for x in nodes:
            ax.add_patch(FancyBboxPatch((x - 0.10, y - 0.06), 0.20, 0.12,
                                        boxstyle="round,pad=0.01,rounding_size=0.03",
                                        facecolor=PANEL, edgecolor=GOLD if i == 0 else CYAN,
                                        lw=0.9, zorder=4))
        ax.text(0.22, y, names[i], color=GREY, ha="left", va="center", fontsize=7)
    for i in range(1, 3):
        for j, parent in enumerate(levels[i - 1]):
            for child in levels[i][3 * j:3 * j + 3]:
                ax.plot([parent, child], [ys[i - 1] + 0.06, ys[i] - 0.06],
                        color=GOLD, lw=0.6, alpha=0.6, zorder=2)
    ax.text(W / 2, 0.26, "Har qatlam 3 barobar aniqlashtiradi; halqa raqami — qatlam manzili",
            color=GREY, ha="center", va="center", fontsize=7.2)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def order(path):
    W, H = 6.9, 1.9
    fig, ax = figure(W, H, seed=37)
    ax.text(W / 2, H - 0.22, "Solishtirish — leksikografik (6.1)", color=GOLD, ha="center",
            va="center", fontsize=10, fontweight="bold")
    fields = [("yadro", "butun son"), ("rejim", "tana < halqa"), ("halqa", "kichik → kichik"),
              ("mantissa", "katta → katta")]
    for i, (name, note) in enumerate(fields):
        x = 0.45 + i * 1.62
        ax.add_patch(FancyBboxPatch((x, 0.55), 1.40, 0.72, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    facecolor=PANEL, edgecolor=GOLD, lw=1.0, zorder=4))
        ax.text(x + 0.70, 1.02, name, color=WHITE, ha="center", va="center", fontsize=9, zorder=5)
        ax.text(x + 0.70, 0.74, note, color=GREY, ha="center", va="center", fontsize=6.6, zorder=5)
    ax.text(W / 2, 0.30, "20 000 sonda 0 buzilish · nan yoʻq · apparat talab qilinmaydi",
            color=CYAN, ha="center", va="center", fontsize=7.2)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def memory(path):
    W, H = 6.9, 2.4
    fig, ax = figure(W, H, seed=41)
    ax.text(W / 2, H - 0.22, "1 mlrd parametr: xotira (7.3)", color=GOLD, ha="center",
            va="center", fontsize=10, fontweight="bold")
    data = [("float32", 4.00, BLUE), ("float16", 2.00, BLUE), ("BZT-R", 2.35, GOLD),
            ("4 bit", 0.43, CYAN), ("4 bit + halqa", 0.35, CYAN)]
    for i, (name, gb, color) in enumerate(data):
        y = 0.45 + i * 0.33
        ax.add_patch(FancyBboxPatch((1.30, y - 0.10), gb * 1.05, 0.20, boxstyle="round,pad=0.01",
                                    facecolor=color, edgecolor="none", alpha=0.9, zorder=3))
        ax.text(1.20, y, name, color=WHITE, ha="right", va="center", fontsize=7.4, zorder=4)
        ax.text(1.38 + gb * 1.05, y, "%.2f GB" % gb, color=WHITE, ha="left", va="center",
                fontsize=7.2, zorder=4)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


def plan(path):
    W, H = 6.9, 2.2
    fig, ax = figure(W, H, seed=47)
    ax.text(W / 2, H - 0.22, "Institut sinovi: T1–T7 (8.2)", color=GOLD, ha="center",
            va="center", fontsize=10, fontweight="bold")
    tests = [("T1", "model", 1), ("T2", "datchik", 1), ("T3", "tezlik", 2), ("T4", "kvant", 3),
             ("T5", "odam", 7), ("T6", "kod", 14), ("T7", "1 TB", 3)]
    x = 0.35
    for name, sub, days in tests:
        w = 0.35 + days * 0.055
        ax.add_patch(FancyBboxPatch((x, 0.65), w, 0.70, boxstyle="round,pad=0.02,rounding_size=0.05",
                                    facecolor=PANEL, edgecolor=GOLD if name != "T7" else CYAN, lw=1.0, zorder=4))
        ax.text(x + w / 2, 1.16, name, color=GOLD if name != "T7" else CYAN, ha="center",
                va="center", fontsize=8, fontweight="bold", zorder=5)
        ax.text(x + w / 2, 0.90, sub, color=WHITE, ha="center", va="center", fontsize=6.4, zorder=5)
        ax.text(x + w / 2, 0.74, "%d kun" % days, color=GREY, ha="center", va="center",
                fontsize=5.8, zorder=5)
        x += w + 0.14
    ax.text(W / 2, 0.32, "Mezonlar oldindan yozilgan — natijadan keyin oʻzgartirilmaydi",
            color=GREY, ha="center", va="center", fontsize=7.2)
    fig.savefig(path, facecolor=BG0)
    plt.close(fig)


if __name__ == "__main__":
    stages(os.path.join(HERE, "fig_ch1_stages.png"))
    intervals(os.path.join(HERE, "fig_ch2_intervals.png"))
    transition(os.path.join(HERE, "fig_ch2_transition.png"))
    compare(os.path.join(HERE, "fig_ch3_compare.png"))
    pipeline(os.path.join(HERE, "fig_ch4_pipeline.png"))
    meas_tree(os.path.join(HERE, "fig_ch5_tree.png"))
    order(os.path.join(HERE, "fig_ch6_order.png"))
    memory(os.path.join(HERE, "fig_ch7_memory.png"))
    plan(os.path.join(HERE, "fig_ch8_plan.png"))
    print("chapter figures ready")

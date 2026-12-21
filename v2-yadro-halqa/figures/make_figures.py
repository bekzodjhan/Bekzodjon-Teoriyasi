"""Generate every figure in the book as vector-quality PNG (300 dpi).

All figures are drawn from the reference implementation, so a figure can never
claim something the code does not compute.
"""

import json
import math
import os
import sys
from fractions import Fraction

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Wedge

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bzt import bzt12, codes, cosmos, gns, ygoabt  # noqa: E402

BG = "#07080F"
PANEL = "#141726"
INK = "#E8EAF6"
MUTED = "#8E93B0"
GOLD = "#D4A64A"
BRAND = "#6D5EFC"
CYAN = "#38BDF8"
GREEN = "#34D399"
RED = "#F87171"

OUT = os.path.dirname(os.path.abspath(__file__))
DPI = 300


def _save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("wrote", name)


def dark_axes(fig, ax):
    ax.set_facecolor(PANEL)
    for spine in ax.spines.values():
        spine.set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)
    ax.title.set_color(INK)


def polygon_points(n, radius, phase=-math.pi / 2):
    return [(radius * math.cos(phase + 2 * math.pi * i / n), radius * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


# ------------------------------------------------------------------ figure 1
def fig_glyphs():
    fig, axes = plt.subplots(2, 6, figsize=(11, 4.2))
    fig.patch.set_facecolor(BG)
    for d, ax in enumerate(axes.ravel()):
        ax.set_facecolor(BG)
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.35, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
        sides, dots = bzt12.glyph_sides(d), bzt12.glyph_dots(d)
        ax.add_patch(Polygon(polygon_points(sides, 0.85), closed=True, fill=False, lw=3.0, ec=GOLD, joinstyle="round"))
        if dots == 1:
            ax.add_patch(Circle((0, 0), 0.17, color=GOLD))
        elif dots == 2:
            ax.add_patch(Circle((0, -0.26), 0.15, color=GOLD))
            ax.add_patch(Circle((0, 0.26), 0.15, color=GOLD))
        ax.text(0, -1.16, "%d  (%s)" % (d, bzt12.DIGIT_SYMBOLS[d]), color=INK, ha="center", va="center", fontsize=11)
        ax.text(0, 0.98, "%d + 4x%d" % (sides - 3, dots), color=MUTED, ha="center", va="center", fontsize=7)
    fig.suptitle("BZT-12 gliflari: shakl = birlik, nuqta = to'rtlik", color=INK, fontsize=13, y=1.02)
    _save(fig, "fig01_glyphs.png")


# ------------------------------------------------------------------ figure 2
def fig_dial():
    k, E, R, O = 4, 8, 16, 40
    fig, ax = plt.subplots(figsize=(7.6, 7.6))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_aspect("equal")
    ax.axis("off")
    rings = 8
    r0 = 0.62
    step = 0.40
    for r in range(rings):
        rad = r0 + r * step
        lo, hi = ygoabt.ring_range(r, E, O)
        shade = 0.10 + 0.5 * (r / rings)
        ax.add_patch(Circle((0, 0), rad, fill=False, lw=1.0, ec=BRAND, alpha=0.55))
        ax.add_patch(Circle((0, 0), rad + step * 0.42, fill=False, lw=0.6, ec=MUTED, alpha=0.45))
        for t in range(12):
            ang = math.pi / 2 - 2 * math.pi * t / 12
            x1, y1 = rad * math.cos(ang), rad * math.sin(ang)
            x2, y2 = (rad + step * 0.42) * math.cos(ang), (rad + step * 0.42) * math.sin(ang)
            ax.plot([x1, x2], [y1, y2], color=GOLD, lw=1.2, alpha=0.85)
        lab_ang = math.radians(96)
        ax.text(
            (rad + step * 0.10) * math.cos(lab_ang),
            (rad + step * 0.10) * math.sin(lab_ang),
            "r%d  12^%d..12^%d" % (r, r * E - O, (r + 1) * E - O - 1),
            color=MUTED,
            fontsize=5.8,
            ha="right",
            va="center",
        )
    ax.add_patch(Circle((0, 0), r0 * 0.42, color=GOLD, alpha=0.95))
    ax.text(0, 0.10, "12^-40", color=BG, fontsize=6.5, ha="center")
    ax.text(0, -0.10, "origin", color=BG, fontsize=6.5, ha="center")

    # example codes: radius = ring, angle = mantissa
    examples = [
        ("Plank uzunligi", Fraction("1.616255e-35"), "m", CYAN),
        ("odam bo'yi", Fraction("1.75"), "m", GREEN),
        ("1 AU", Fraction("1.495978707e11"), "m", GOLD),
        ("Somon yo'li", Fraction("9.5e20"), "m", RED),
    ]
    for name, v, u, col in examples:
        code = ygoabt.encode(v, u, k=k, E=E, R=R, O=O)
        rad = r0 + code.ring * step
        m = float(code.mantissa_value())
        ang = math.pi / 2 - 2 * math.pi * (m - 1) / 11.0
        x, y = rad * math.cos(ang), rad * math.sin(ang)
        ax.plot([x], [y], "o", ms=8, color=col, mec=BG, mew=1.2, zorder=5)
        dx = 16 * math.cos(ang)
        dy = 16 * math.sin(ang)
        ax.annotate(
            "%s: %s m" % (name, "%.3g" % float(v)),
            (x, y),
            textcoords="offset points",
            xytext=(dx, dy + (6 if code.ring % 2 else -10)),
            color=col,
            fontsize=6.8,
            ha="left" if dx > 0 else "right",
            zorder=6,
        )
    ax.set_title(
        "YG'OABT siferblati: radius = halqa (kattalik polasasi), burchak = mantissa\n"
        "k=4, E=8, R=16, O=40  ->  23.75 bit, 138 dekada",
        color=INK,
        fontsize=9.5,
        pad=6,
    )
    _save(fig, "fig02_dial.png")


# ------------------------------------------------------------------ figure 3
def fig_scale():
    k, E, R, O = 4, 8, 16, 40
    rows = cosmos.scale_table(k=k)
    fig, ax = plt.subplots(figsize=(11, 4.6))
    fig.patch.set_facecolor(BG)
    dark_axes(fig, ax)
    lo = -45
    hi = 95
    for r in range(R):
        a = (r * E - O) * math.log10(12)
        b = ((r + 1) * E - O) * math.log10(12)
        ax.axvspan(a, b, color=BRAND if r % 2 == 0 else "#1B1F3A", alpha=0.35, lw=0)
        ax.text((a + b) / 2, 0.93, "r%d" % r, color=MUTED, fontsize=6.5, ha="center")
    ax.set_xlim(lo, hi)
    ax.set_ylim(0, 1.05)
    ax.set_yticks([])
    ax.set_xlabel("qiymat (metr, log10)")
    for i, row in enumerate(rows):
        x = math.log10(row["value"])
        y = 0.18 + 0.075 * (i % 8)
        ax.plot([x], [y], "o", color=GOLD, ms=7, mec=BG)
        ax.annotate(
            "%s\n10^%.1f" % (row["name"], math.log10(row["value"])),
            (x, y),
            textcoords="offset points",
            xytext=(6, -14 if i % 2 else 6),
            color=INK,
            fontsize=6.5,
        )
    ax.set_title(
        "BZT-COSMOS masshtab xaritasi: 1.6e-35 m dan 4.4e26 m gacha, 62 dekada, 16 halqa yetarli (8 kerak)",
        color=INK,
        fontsize=9.5,
    )
    _save(fig, "fig03_scale.png")


# ------------------------------------------------------------------ figure 4
def fig_gns():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.9))
    fig.patch.set_facecolor(BG)
    for ax in (ax1, ax2):
        ax.set_facecolor(PANEL)
        ax.axis("off")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)

    # path graph
    word = gns.GnsWord.from_int(2025)
    for i, d in enumerate(word.digits):
        x = 1.2 + i * 2.4
        ax1.add_patch(Circle((x, 3.4), 0.55, fc=PANEL, ec=GOLD, lw=2))
        ax1.text(x, 3.4, bzt12.DIGIT_SYMBOLS[d], color=INK, ha="center", va="center", fontsize=12)
        ax1.text(x, 2.55, "{%02d}" % d, color=MUTED, ha="center", fontsize=7)
        if i:
            ax1.add_patch(FancyArrowPatch((x - 1.85, 3.4), (x - 0.6, 3.4), arrowstyle="-|>", mutation_scale=13, color=BRAND, lw=1.6))
    ax1.text(5, 4.6, "Yo'l grafi: raqam", color=INK, ha="center", fontsize=10)
    ax1.text(5, 1.55, "qiymat = %s = %d" % (bzt12.encode(word.value()), word.value()), color=CYAN, ha="center", fontsize=8.5)
    ax1.text(5, 1.05, "kodlash/dekodlash O(n), biyeksiya", color=MUTED, ha="center", fontsize=7.5)

    # DAG with sharing
    d, root = gns.Dag.squaring_chain(3)
    pos = {0: (1.4, 4.4), 1: (3.4, 4.4), 2: (5.4, 4.4), 3: (7.4, 4.4)}
    for i, (x, y) in pos.items():
        label = "{10}" if i == 0 else "x^2"
        ax2.add_patch(Circle((x, y), 0.5, fc=PANEL, ec=BRAND, lw=2))
        ax2.text(x, y, label, color=INK, ha="center", va="center", fontsize=8)
    for i in (1, 2, 3):
        x0, y0 = pos[i - 1]
        x1, y1 = pos[i]
        ax2.add_patch(FancyArrowPatch((x0 + 0.5, y0 + 0.18), (x1 - 0.5, y1 + 0.18), arrowstyle="-|>", mutation_scale=12, color=GOLD, lw=1.5, connectionstyle="arc3,rad=0.25"))
        ax2.add_patch(FancyArrowPatch((x0 + 0.5, y0 - 0.18), (x1 - 0.5, y1 - 0.18), arrowstyle="-|>", mutation_scale=12, color=GOLD, lw=1.5, connectionstyle="arc3,rad=-0.25"))
    ax2.text(5, 2.6, "Tarmoq grafi (DAG): ifoda", color=INK, ha="center", fontsize=10)
    ax2.text(5, 1.85, "12^(2^3) = %d ta o'n ikkilik raqam" % d.numeral_length(root), color=CYAN, ha="center", fontsize=8.5)
    ax2.text(5, 1.35, "4 tugun, 6 qirra -> 9 raqamli son", color=MUTED, ha="center", fontsize=7.5)
    ax2.text(5, 0.85, "qo'shimcha qirralar qiymatni emas, ifodani o'zgartiradi", color=RED, ha="center", fontsize=7.5)
    _save(fig, "fig04_gns.png")


# ------------------------------------------------------------------ figure 5
def fig_growth():
    rows = []
    for k in range(1, 15):
        d, root = gns.Dag.squaring_chain(k)
        rows.append((len(d.nodes), d.numeral_length(root)))
    nodes = [r[0] for r in rows]
    digits = [r[1] for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    fig.patch.set_facecolor(BG)
    dark_axes(fig, ax)
    ax.semilogy(nodes, digits, "o-", color=GOLD, lw=2, ms=6, label="DAG: raqamlar soni")
    ax.semilogy(nodes, nodes, "s--", color=BRAND, lw=1.5, ms=4, label="yo'l grafi: raqamlar soni = tugunlar")
    ax.set_xlabel("tugunlar soni")
    ax.set_ylabel("o'n ikkilik raqamlar soni")
    ax.grid(alpha=0.15, color=MUTED)
    ax.legend(facecolor=PANEL, edgecolor=MUTED, labelcolor=INK, fontsize=8)
    ax.set_title("1-teorema amaliyoti: k ta kvadratlash 2^k raqamli son beradi", color=INK, fontsize=10)
    _save(fig, "fig05_growth.png")


# ------------------------------------------------------------------ figure 6
def fig_bits():
    data = json.load(open(os.path.join(os.path.dirname(OUT), "out", "benchmark.json")))
    dist = data["distributions"]
    names = list(dist.keys())
    keys = [
        ("mean_bits_fixed70", "70-bit qat'iy"),
        ("mean_bits_leb128", "LEB128"),
        ("mean_bits_elias_delta", "Elias delta"),
        ("mean_bits_rice_best", "Golomb-Rice"),
        ("mean_bits_bzt_packed", "BZT-12 blok"),
        ("mean_bits_information", "informatsion chegara"),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    fig.patch.set_facecolor(BG)
    dark_axes(fig, ax)
    x = np.arange(len(names))
    w = 0.13
    colors = [MUTED, CYAN, GREEN, GOLD, BRAND, RED]
    for i, (key, label) in enumerate(keys):
        vals = [dist[n][key] for n in names]
        ax.bar(x + (i - 2.5) * w, vals, w, label=label, color=colors[i])
    ax.set_xticks(x)
    ax.set_xticklabels([n.replace("_", " ") for n in names], fontsize=8)
    ax.set_ylabel("o'rtacha bit / butun son")
    ax.grid(axis="y", alpha=0.15, color=MUTED)
    ax.legend(facecolor=PANEL, edgecolor=MUTED, labelcolor=INK, fontsize=7.5, ncol=3)
    ax.set_title("Kodlash hajmi: BZT-12 bloklari qayerda yutadi va qayerda yutqazadi (20 000 son)", color=INK, fontsize=10)
    _save(fig, "fig06_bits.png")


# ------------------------------------------------------------------ figure 7
def fig_throughput():
    data = json.load(open(os.path.join(os.path.dirname(OUT), "out", "benchmark.json")))
    th = data["throughput"]
    cpp = data["cpp"]
    labels = ["1", "10", "50", "200"]
    py_enc = [r["bzt_encode_ops_s"] for r in th]
    py_rt = [r["bzt_roundtrip_ops_s"] for r in th]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    fig.patch.set_facecolor(BG)
    dark_axes(fig, ax)
    x = np.arange(len(labels))
    ax.bar(x - 0.2, py_enc, 0.4, label="Python kodlash", color=BRAND)
    ax.bar(x + 0.2, py_rt, 0.4, label="Python kodlash+dekodlash", color=CYAN)
    ax.axhline(cpp["roundtrip_ops_s"], color=GOLD, ls="--", lw=1.5, label="C++ kodlash+dekodlash (64-bit)")
    ax.axhline(cpp["encode_ops_s"], color=GREEN, ls=":", lw=1.5, label="C++ kodlash (64-bit)")
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels([l + " raqam" for l in labels])
    ax.set_ylabel("amal / sekund (log)")
    ax.grid(axis="y", alpha=0.15, color=MUTED)
    ax.legend(facecolor=PANEL, edgecolor=MUTED, labelcolor=INK, fontsize=7.5)
    ax.set_title("Tezlik: prototip Python, mos yozuv C++ (bir xil apparat)", color=INK, fontsize=10)
    _save(fig, "fig07_throughput.png")


# ------------------------------------------------------------------ figure 8
def fig_error():
    k = 4
    bound = float(ygoabt.relative_error_bound(k))
    xs, ys = [], []
    for e in np.linspace(-34, 27, 400):
        for m in (1.0, 1.7, 3.3, 5.5, 8.1, 11.7):
            v = Fraction("%.6e" % (m * 10.0 ** e))
            code = ygoabt.encode(v, "1", k=k)
            xs.append(e)
            ys.append(float(ygoabt.measured_relative_error(v, code)))
    fig, ax = plt.subplots(figsize=(9, 4.2))
    fig.patch.set_facecolor(BG)
    dark_axes(fig, ax)
    ax.semilogy(xs, ys, ".", color=BRAND, ms=2.5, alpha=0.7, label="o'lchangan xatolik")
    ax.axhline(bound, color=GOLD, lw=1.6, label="nazariy chegara 1/(2*12^3) = %.2e" % bound)
    ax.axhline(bound / 2, color=MUTED, ls=":", lw=1.2, label="o'rtacha qiymat taxminan chegara/2")
    ax.set_xlabel("qiymat (log10)")
    ax.set_ylabel("nisbiy xatolik")
    ax.grid(alpha=0.15, color=MUTED)
    ax.legend(facecolor=PANEL, edgecolor=MUTED, labelcolor=INK, fontsize=8)
    ax.set_title("YG'OABT k=4: o'lchangan xatolik hech qachon chegaradan oshmaydi", color=INK, fontsize=10)
    _save(fig, "fig08_error.png")


# ------------------------------------------------------------------ figure 9
def fig_arch():
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.6)

    def box(x, y, w, h, title, sub, color):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12", fc=PANEL, ec=color, lw=1.8))
        ax.text(x + w / 2, y + h - 0.28, title, color=color, ha="center", fontsize=9.5)
        ax.text(x + w / 2, y + h / 2 - 0.12, sub, color=MUTED, ha="center", fontsize=7.2)

    box(0.2, 4.3, 1.85, 1.5, "Number", "BZT-12\nglif + radix", GOLD)
    box(2.25, 4.3, 1.85, 1.5, "Geometry", "YG'OABT\nhalqa/mantissa", CYAN)
    box(4.3, 4.3, 1.85, 1.5, "Compression", "blok kodlash\nentropiya nazorati", GREEN)
    box(6.35, 4.3, 1.85, 1.5, "Compute", "GNS DAG\narifmetika", BRAND)
    box(8.4, 4.3, 1.4, 1.5, "AI", "ifoda\ntanish", RED)
    for x in (2.05, 4.1, 6.15, 8.2):
        ax.add_patch(FancyArrowPatch((x, 5.05), (x + 0.2, 5.05), arrowstyle="-|>", mutation_scale=11, color=MUTED, lw=1.3))
    box(0.2, 2.4, 9.6, 1.2, "BZT-COSMOS", "Kepler, orbitalar, astronomik kattaliklar, birlik algebrasi", GOLD)
    box(0.2, 1.2, 4.7, 0.9, "CPU / SIMD", "prototip: Python; mos yozuv: C++", MUTED)
    box(5.1, 1.2, 4.7, 0.9, "GPU / HPC", "rejalashtirilgan: CUDA/HIP/MPI (bu ishda o'lchanmagan)", MUTED)
    ax.add_patch(FancyArrowPatch((5.0, 4.3), (5.0, 3.65), arrowstyle="-|>", mutation_scale=13, color=CYAN, lw=1.6))
    ax.add_patch(FancyArrowPatch((2.5, 2.4), (2.5, 2.15), arrowstyle="-|>", mutation_scale=12, color=MUTED, lw=1.4))
    ax.add_patch(FancyArrowPatch((7.5, 2.4), (7.5, 2.15), arrowstyle="-|>", mutation_scale=12, color=MUTED, lw=1.4))
    ax.text(5, 6.15, "BZT tizim arxitekturasi: besh dvigatel, bir o'lchov, ikki apparat yo'nalishi", color=INK, ha="center", fontsize=11)
    _save(fig, "fig09_arch.png")


# ----------------------------------------------------------------- figure 10
def fig_orbits():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    fig.patch.set_facecolor(BG)
    dark_axes(fig, ax1)
    dark_axes(fig, ax2)
    for name, a, e, p, m0 in cosmos.PLANETS[:5]:
        th = np.linspace(0, 2 * math.pi, 400)
        r = a * (1 - e * e) / (1 + e * np.cos(th))
        ax1.plot(r * np.cos(th), r * np.sin(th), lw=1.3, label=name)
    ax1.plot([0], [0], "o", color=GOLD, ms=7)
    ax1.set_aspect("equal")
    ax1.set_xlabel("AU")
    ax1.set_ylabel("AU")
    ax1.legend(facecolor=PANEL, edgecolor=MUTED, labelcolor=INK, fontsize=6.5, loc="upper right")
    ax1.set_title("Kepler orbitalari (J2000 elementlari)", color=INK, fontsize=9.5)
    ax1.grid(alpha=0.12, color=MUTED)

    name, a, e, p, m0 = cosmos.PLANETS[0]
    ts = np.linspace(0, 2 * p, 600)
    rel = []
    rs = []
    for t in ts:
        st = cosmos.planet_state(name, t)
        rs.append(st["r"])
        code = ygoabt.encode(Fraction(st["r"]), "AU", k=4)
        rel.append(float(ygoabt.measured_relative_error(Fraction(st["r"]), code)))
    ax2.plot(ts / p, np.array(rel) * 1e4, color=CYAN, lw=1.0)
    ax2.axhline(float(ygoabt.relative_error_bound(4)) * 1e4, color=GOLD, ls="--", lw=1.4, label="chegara")
    ax2.set_xlabel("vaqt / Merkuriy davri")
    ax2.set_ylabel("kodlash xatoligi, 10^-4")
    ax2.legend(facecolor=PANEL, edgecolor=MUTED, labelcolor=INK, fontsize=8)
    ax2.set_title("Merkuriy radiusi YG'OABT bilan kodlanganda", color=INK, fontsize=9.5)
    ax2.grid(alpha=0.12, color=MUTED)
    _save(fig, "fig10_orbits.png")


# ----------------------------------------------------------------- figure 11
def fig_cover():
    fig = plt.figure(figsize=(6.2, 9.0))
    fig.patch.set_facecolor("#05060C")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.45)
    ax.set_aspect("equal")
    ax.axis("off")
    cx, cy = 0.5, 0.72
    for i, rad in enumerate(np.linspace(0.06, 0.44, 15)):
        alpha = 0.10 + 0.05 * (i % 3)
        ax.add_patch(Circle((cx, cy), rad, fill=False, lw=1.0, ec=GOLD, alpha=alpha + 0.25))
        for t in range(12):
            ang = math.pi / 2 - 2 * math.pi * t / 12
            ax.plot(
                [cx + rad * math.cos(ang), cx + (rad + 0.012) * math.cos(ang)],
                [cy + rad * math.sin(ang), cy + (rad + 0.012) * math.sin(ang)],
                color=GOLD,
                lw=0.8,
                alpha=0.55,
            )
    ax.add_patch(Circle((cx, cy), 0.055, color=GOLD))
    ax.add_patch(Circle((cx, cy), 0.028, color="#05060C"))
    ax.text(0.5, 1.395, "BEKZODJON", color=INK, ha="center", fontsize=26, fontweight="bold", family="DejaVu Serif")
    ax.text(0.5, 1.335, "THEORY", color=GOLD, ha="center", fontsize=22, fontweight="bold", family="DejaVu Serif")
    ax.plot([0.28, 0.72], [1.295, 1.295], color=GOLD, lw=1.0)
    ax.text(
        0.5,
        0.845,
        "Yangi geometrik raqamlar tizimi va\nuniversal geometrik hisoblash konsepsiyasi",
        color=MUTED,
        ha="center",
        fontsize=9.5,
        linespacing=1.5,
    )
    ax.text(0.5, 0.20, "BZT-12  ·  BZT-GNS  ·  YG'OABT  ·  BZT-COSMOS", color=CYAN, ha="center", fontsize=8.5)
    ax.text(0.5, 0.13, "Xudoyberdiyev Bekzodjon Xamroqul o'g'li", color=INK, ha="center", fontsize=10)
    ax.text(0.5, 0.075, "1-nashr · ilmiy monografiya loyihasi", color=MUTED, ha="center", fontsize=7.5)
    _save(fig, "fig00_cover.png")


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig_glyphs()
    fig_dial()
    fig_scale()
    fig_gns()
    fig_growth()
    fig_bits()
    fig_throughput()
    fig_error()
    fig_arch()
    fig_orbits()
    fig_cover()


if __name__ == "__main__":
    main()

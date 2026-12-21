"""A3 poster: BZT-R — yadro va halqalar (eng kuchli koʻrinish)."""

import math
import os
import random
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402
from style import ring_stage  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

BG0 = "#04050C"
BG1 = "#0B1226"
GOLD = "#E0B457"
BLUE = "#4C8DFF"
CYAN = "#5FD3F3"
WHITE = "#F4F0E6"
GREY = "#9AA3BA"
PANEL = "#0A0F1E"


def cosmic(ax, w, h, seed=21):
    c0 = np.array(matplotlib.colors.to_rgb(BG0))
    c1 = np.array(matplotlib.colors.to_rgb(BG1))
    t = np.linspace(0, 1, 256).reshape(-1, 1)
    grad = np.zeros((256, 256, 3))
    for i in range(3):
        grad[:, :, i] = c0[i] + (c1[i] - c0[i]) * t
    ax.imshow(grad, extent=(0, w, 0, h), origin="lower", aspect="auto", zorder=0)
    rnd = random.Random(seed)
    for _ in range(900):
        ax.plot([rnd.uniform(0, w)], [rnd.uniform(0, h)], "o", color=WHITE,
                ms=rnd.uniform(0.2, 1.3), alpha=rnd.uniform(0.12, 0.75), zorder=1)


def emblem(ax, cx, cy, r):
    for k in range(16):
        ang = 2 * math.pi * k / 16
        ax.plot([cx + r * 0.55 * math.cos(ang), cx + r * math.cos(ang)],
                [cy + r * 0.55 * math.sin(ang), cy + r * math.sin(ang)],
                color=GOLD, lw=0.8, alpha=0.75, zorder=3)
    for k in range(3):
        ax.add_patch(Circle((cx, cy), r * (0.22 + 0.11 * k), fill=False,
                            lw=0.9, color=GOLD if k % 2 == 0 else BLUE, alpha=0.9, zorder=3))
    ax.add_patch(Circle((cx, cy), r * 0.10, facecolor="#111C36", edgecolor=GOLD, lw=0.9, zorder=4))
    ax.text(cx, cy, "0", color=GOLD, ha="center", va="center", fontsize=r * 13, fontweight="bold", zorder=5)
    ax.text(cx, cy - r - 0.28, "Bekzodjon Teoriyasi", color=GOLD, ha="center", va="center",
            fontsize=13, fontweight="bold", zorder=5)


def dial(ax, cx, cy, R):
    for k in range(1, 7):
        ax.add_patch(Circle((cx, cy), R * k / 6.0, fill=False, lw=1.4,
                            color=GOLD if k % 2 else BLUE, alpha=0.9, zorder=3))
    for k in range(12):
        ang = 2 * math.pi * k / 12
        ax.plot([cx, cx + R * 1.05 * math.cos(ang)], [cy, cy + R * 1.05 * math.sin(ang)],
                color=GOLD, lw=0.7, alpha=0.4, zorder=2)
    ax.add_patch(Circle((cx, cy), R * 0.15, facecolor="#101A33", edgecolor=GOLD, lw=1.6, zorder=4))
    ax.text(cx, cy, "0", color=GOLD, ha="center", va="center", fontsize=R * 9, fontweight="bold", zorder=5)
    rings = [(1, "0.9"), (2, "0.99"), (3, "0.999"), (4, "0.9999"), (5, "0.99999")]
    for k, text in rings:
        ax.text(cx, cy + R * k / 6.0 + R * 0.03, text, color=WHITE, ha="center", va="bottom",
                fontsize=9.5, zorder=6)
    counts = [(150, "10"), (120, "30"), (60, "30"), (30, "60"), (0, "90"), (90, "100")]
    for deg, text in counts:
        ang = math.radians(deg)
        ax.text(cx + R * 1.13 * math.cos(ang), cy + R * 1.13 * math.sin(ang), text,
                color=GOLD, ha="center", va="center", fontsize=13, fontweight="bold", zorder=6)
    decades = [(225, "10³"), (200, "10⁶"), (245, "10⁹"), (270, "10¹²"), (295, "10¹⁵"), (320, "10²¹")]
    for deg, text in decades:
        ang = math.radians(deg)
        ax.text(cx + R * 1.30 * math.cos(ang), cy + R * 1.30 * math.sin(ang), text,
                color=CYAN, ha="center", va="center", fontsize=11, zorder=6)


def panel(ax, x, y, w, h, title, lines, accent=GOLD, fs=12.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.10",
                                facecolor=PANEL, edgecolor=accent, lw=1.3, alpha=0.95, zorder=4))
    ax.text(x + w / 2, y + h - 0.24, title, color=accent, ha="center", va="center",
            fontsize=fs * 1.25, fontweight="bold", zorder=5)
    ty = y + h - 0.56
    for line in lines:
        ax.text(x + 0.20, ty, line, color=WHITE, ha="left", va="top", fontsize=fs, zorder=5)
        ty -= 0.27


def build(path_png, path_pdf=None):
    W, H = 16.54, 11.69
    fig, ax = plt.subplots(figsize=(W, H), dpi=200)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    cosmic(ax, W, H)

    ax.text(W / 2, 10.75, "BZT-R", color=GOLD, ha="center", va="center", fontsize=64, fontweight="bold")
    ax.text(W / 2, 10.10, "YADRO VA HALQALAR — YAGONA OʻLCHOV TIZIMI", color=WHITE,
            ha="center", va="center", fontsize=21, fontweight="bold")
    ax.text(W / 2, 9.72, "Algebra · Arifmetika · Algoritm · Astronomiya · Kvant · AI · Bekzodjon Teoriyasi",
            color=GREY, ha="center", va="center", fontsize=12.5)
    ax.plot([W * 0.30, W * 0.70], [9.50, 9.50], color=GOLD, lw=1.0)

    emblem(ax, 1.25, 9.80, 0.50)

    ax.add_patch(FancyBboxPatch((12.15, 8.62), 4.05, 0.95, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=PANEL, edgecolor=GOLD, lw=1.0, alpha=0.95, zorder=4))
    ax.text(14.17, 9.34, "“Cheksizlik endi mavhum emas —", color=WHITE, ha="center", va="center",
            fontsize=10.0, style="italic", zorder=5)
    ax.text(14.17, 9.05, "u aniq, oʻlchanadigan haqiqat.”  — BZT", color=WHITE, ha="center",
            va="center", fontsize=10.0, style="italic", zorder=5)

    stage_labels = [("0 – 1", "ichki aylana"), ("1 – 2", "quyosh halqasi"),
                    ("10 – 100", "nur qatlami"), ("10³ – 10⁶", "kosmik halqa"),
                    ("10ⁿ", "cheksiz kengayish")]
    for i, (title, sub) in enumerate(stage_labels):
        cx = 5.35 + i * 1.42
        ring_stage(ax, cx, 9.22, 0.26, i + 1)
        ax.text(cx, 8.78, title, color=GOLD, ha="center", va="center", fontsize=9.5, fontweight="bold")
        ax.text(cx, 8.58, sub, color=GREY, ha="center", va="center", fontsize=7.6)
        if i < 4:
            ax.annotate("", xy=(cx + 0.62, 9.22), xytext=(cx + 0.36, 9.22),
                        arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.3))

    dial(ax, 8.27, 5.55, 1.95)

    panel(ax, 0.35, 6.55, 4.45, 1.85, "ICHKI DARAJALAR (0 → 1)",
          ["0.9 — 1-halqa · 30 bit", "0.99 — 2-halqa · 27 bit", "0.999 — 3-halqa · 23 bit",
           "0.9999 — 4-halqa · 20 bit", "0.99999 — 5-halqa · 17 bit"])
    panel(ax, 0.35, 4.55, 4.45, 1.85, "YADRO ALMASHINUVI",
          ["0.9999 → 1 yangi yadro", "1.9999 → 2 yangi yadro",
           "Halqa hisobi noldan boshlanadi", "Oʻtish uzluksiz — teshik yoʻq"])
    panel(ax, 0.35, 2.55, 4.45, 1.85, "KVANT VA KOSMOS",
          ["Halqa — oʻlchov daraxti qatlami", "Amplituda 0…1 — chegara yaqin",
           "Natija aniqligi bilan saqlanadi", "Kosmik qoldiq: 1 − 10⁻ᵏ"])

    panel(ax, 11.75, 6.55, 4.45, 1.85, "ASOSIY PRINSIP",
          ["✓  Har son — yadro + halqa", "✓  Har halqa 10 barobar aniqlik",
           "✓  1 ga yetganda — yangi yadro", "✓  Cheksizlik yoʻq, halqa qoʻshiladi",
           "✓  Tartib — butun son bilan"], accent=CYAN)
    panel(ax, 11.75, 4.55, 4.45, 1.85, "AFZALLIKLARI",
          ["★  Aniqlik 21× … 9.4 mln×", "★  Kod 27 → 13 bit",
           "★  1 − 10⁻⁷: xato 19 % → 0.00003 %", "★  Siqish 1.3–1.4× (halqa kodi)"], accent=CYAN)
    panel(ax, 11.75, 2.55, 4.45, 1.85, "ILMIY MAQSAD",
          ["Kosmos, kvant va AI hisoblarida", "aniq savol → aniq javob",
           "Har natija oʻz aniqligini aytadi", "1 TB → 83 GB (xato eʼlon qilingan)"], accent=CYAN)

    ax.text(W / 2, 1.95, "HAR HALQA — BITTA ANIQLASHTIRISH", color=GOLD, ha="center",
            va="center", fontsize=27, fontweight="bold")
    ax.text(W / 2, 1.45, "Son chegaraga qanchalik yaqin boʻlsa, shunchalik aniq yoziladi.",
            color=WHITE, ha="center", va="center", fontsize=13)
    ax.text(W / 2, 0.85, "∞", color=GOLD, ha="center", va="center", fontsize=34)
    ax.text(W / 2 + 0.55, 0.85, "Cheksizlik endi hisoblanadi…", color=GREY, ha="left",
            va="center", fontsize=13)
    ax.text(0.45, 0.32, "BZT-R · 2026 · Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli",
            color=GREY, ha="left", va="center", fontsize=9)

    fig.savefig(path_png, facecolor=BG0)
    if path_pdf:
        fig.savefig(path_pdf, facecolor=BG0)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    build(os.path.join(HERE, "poster_a3.png"), os.path.join(ROOT, "out", "BZT_POSTER_A3.pdf"))
    print("poster ready")

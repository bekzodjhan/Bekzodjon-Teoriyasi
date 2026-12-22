"""Bekzodjon Theory — beshinchi nashr (PDF generatori).

    python3 exp/run_all.py      # barcha raqamlarni hisoblaydi
    python3 book5.py            # out/Bekzodjon_Theory_5_nashr.pdf

Kitobdagi har bir raqam out/results5.json dan olinadi; qo'lda kiritilgan
o'lchov yo'q.
"""

import json
import math
import os
import re
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter

from reportlab.lib.colors import HexColor, Color, white
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, FrameBreak, HRFlowable,
                                Image, KeepTogether, NextPageTemplate, PageBreak, PageTemplate,
                                Paragraph, Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from core import ring as RING  # noqa: E402

ring_key = RING.order_key
ring_key_pair = RING.key_from_pair
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "out")
FIG = os.path.join(OUT, "fig")
os.makedirs(FIG, exist_ok=True)

R = json.load(open(os.path.join(OUT, "results5.json")))

# ---------------------------------------------------------------- typography
NAVY = HexColor("#0A1030")
INK = HexColor("#12161F")
GREY = HexColor("#5B6478")
RULE = HexColor("#D9DEEA")
GOLD = HexColor("#B9862B")
GOLD_L = HexColor("#E8C77A")
BLUE = HexColor("#2C5C9E")
PALE = HexColor("#F3F5FB")
CREAM = HexColor("#FBF6EA")
MUTED = HexColor("#8A93A8")
GOLD_H, BLUE_H, NAVY_H, GREY_H = "#B9862B", "#2C5C9E", "#0A1030", "#5B6478"

for name, file in [
    ("Serif", "IBMPlexSerif-Regular.ttf"),
    ("SerifB", "IBMPlexSerif-Bold.ttf"),
    ("SerifI", "IBMPlexSerif-Italic.ttf"),
    ("SerifSB", "IBMPlexSerif-SemiBold.ttf"),
    ("SerifSBI", "IBMPlexSerif-SemiBoldItalic.ttf"),
    ("Sans", "IBMPlexSans-Regular.ttf"),
    ("SansM", "IBMPlexSans-Medium.ttf"),
    ("SansSB", "IBMPlexSans-SemiBold.ttf"),
    ("SansB", "IBMPlexSans-Bold.ttf"),
    ("Mono", "IBMPlexMono-Regular.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONTS, file)))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="SerifB", italic="SerifI",
                              boldItalic="SerifSBI")
pdfmetrics.registerFont(TTFont("Math", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))

W, H = A4
ML = MR = 52
CW = W - ML - MR
TOP, BOT = 64, 52

BODY = ParagraphStyle("body", fontName="Serif", fontSize=10.2, leading=15.8,
                      textColor=INK, alignment=TA_JUSTIFY, spaceAfter=7,
                      hyphenationLang="", embeddedHyphenation=0)
BODY1 = ParagraphStyle("body1", parent=BODY, firstLineIndent=0)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=8.7, leading=12.4,
                       textColor=GREY, alignment=TA_LEFT, spaceAfter=4)
CAP = ParagraphStyle("cap", parent=SMALL, fontSize=8.4, leading=11.8, spaceBefore=4,
                     spaceAfter=10, alignment=TA_CENTER, textColor=GREY)
LEAD = ParagraphStyle("lead", parent=BODY, fontName="SerifI", fontSize=11.4, leading=17.6,
                      textColor=NAVY, spaceAfter=12, alignment=TA_LEFT)
H1 = ParagraphStyle("h1", fontName="SansSB", fontSize=21, leading=25, textColor=NAVY,
                    spaceBefore=0, spaceAfter=2)
H2 = ParagraphStyle("h2", fontName="SansSB", fontSize=11.6, leading=15.4, textColor=BLUE,
                    spaceBefore=13, spaceAfter=4)
H3 = ParagraphStyle("h3", fontName="SansSB", fontSize=9.8, leading=13, textColor=INK,
                    spaceBefore=9, spaceAfter=3)
QUOTE = ParagraphStyle("quote", parent=BODY, fontName="SerifI", leftIndent=16, rightIndent=10,
                       textColor=NAVY, spaceBefore=4, spaceAfter=8)
CELL = ParagraphStyle("cell", fontName="Serif", fontSize=8.5, leading=11.2, textColor=INK)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="SerifSB")
HEAD = ParagraphStyle("head", fontName="SansSB", fontSize=8.2, leading=10.6, textColor=white)
CODE = ParagraphStyle("code", fontName="Mono", fontSize=7.3, leading=9.9, textColor=INK,
                      backColor=PALE, borderPadding=7, leftIndent=8, spaceBefore=4, spaceAfter=9)


_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789−+")
_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉ₖ", "0123456789k")
_SUP_RE = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+")
_SUB_RE = re.compile(r"[₀₁₂₃₄₅₆₇₈₉ₖ]+")
_MATH = "∈⌊⌋⌈⌉⟹∝"


def rich(text):
    """Convert unicode super/subscripts and rare math glyphs to markup."""
    if not isinstance(text, str):
        return text
    text = _SUP_RE.sub(lambda m: "<super>" + m.group(0).translate(_SUP) + "</super>", text)
    text = _SUB_RE.sub(lambda m: "<sub>" + m.group(0).translate(_SUB) + "</sub>", text)
    text = text.replace("∎", '<font name="Math" size="7.5">■</font>')
    out, run = [], []
    for ch in text:
        if ch in _MATH:
            if run:
                out.append("".join(run)); run = []
            out.append(f'<font name="Math">{ch}</font>')
        else:
            run.append(ch)
    if run:
        out.append("".join(run))
    return "".join(out)


def P(text, style=BODY):
    return Paragraph(rich(text), style)


def TH(t):
    return Paragraph(rich(t), HEAD)


def TC(t, bold=False):
    return Paragraph(rich(str(t)), CELLB if bold else CELL)


def table(rows, widths, head=True, align=None, highlight=None, small=False):
    data = []
    for i, row in enumerate(rows):
        data.append([TH(c) if (head and i == 0) else TC(c, bold=(i == 0 and not head))
                     for c in row])
    t = Table(data, colWidths=[w * CW for w in widths], repeatRows=1 if head else 0,
              hAlign="CENTER")
    style = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -1), 0.35, RULE),
    ]
    if head:
        style += [("BACKGROUND", (0, 0), (-1, 0), NAVY),
                  ("LINEBELOW", (0, 0), (-1, 0), 1.2, GOLD),
                  ("TOPPADDING", (0, 0), (-1, 0), 4.5),
                  ("BOTTOMPADDING", (0, 0), (-1, 0), 4.5)]
        for i in range(1, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), PALE))
    if highlight:
        for i in highlight:
            style.append(("BACKGROUND", (0, i), (-1, i), CREAM))
            style.append(("LINEBEFORE", (0, i), (0, i), 2.2, GOLD))
    if align:
        for col, how in align.items():
            style.append(("ALIGN", (col, 0), (col, -1), how))
    t.setStyle(TableStyle(style))
    return t


class Callout(Flowable):
    """Text block with a gold bar; used for results and warnings."""

    def __init__(self, text, kind="result", width=CW):
        super().__init__()
        self.para = Paragraph(rich(text), ParagraphStyle("co", parent=BODY, fontSize=9.4,
                                                        leading=13.8, spaceAfter=0))
        self.width = width
        self.kind = kind

    def wrap(self, aw, ah):
        self.para.wrap(self.width - 24, ah)
        self.height = self.para.height + 16
        return self.width, self.height

    def draw(self):
        c = self.canv
        bg = CREAM if self.kind == "result" else HexColor("#F2F4F8")
        bar = GOLD if self.kind == "result" else BLUE
        c.setFillColor(bg)
        c.rect(0, 0, self.width, self.height, fill=1, stroke=0)
        c.setFillColor(bar)
        c.rect(0, 0, 3, self.height, fill=1, stroke=0)
        self.para.drawOn(c, 14, 8)


def callout(text, kind="result"):
    return KeepTogether([Spacer(1, 4), Callout(text, kind), Spacer(1, 8)])


def bullets(items, style=BODY):
    out = []
    for it in items:
        out.append(Paragraph(f'<bullet>&bull;</bullet>{it}',
                             ParagraphStyle("bl", parent=style, leftIndent=13, bulletIndent=2,
                                            spaceAfter=3)))
    return out


def code(text):
    text = text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    return Preformatted(text, CODE)


# ------------------------------------------------------------ number formats
def n(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return f"{v:,}".replace(",", "\u2009")


def g(v, digits=2):
    """Scientific notation in the book's style: 6.0·10^-8."""
    if v == 0:
        return "0"
    if v is None:
        return "—"
    e = int(math.floor(math.log10(abs(v))))
    m = v / 10 ** e
    if round(m, digits) >= 10:
        e += 1
        m /= 10
    if -2 <= e <= 3:
        return f"{v:.{digits}f}" if abs(v) < 1 else n(round(v, digits))
    sup = str(abs(e)).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
    sign = "−" if e < 0 else ""
    return f"{m:.{digits}f}·10{sign}{sup}"


def pct(v, digits=1):
    return f"{100 * v:.{digits}f}%"


# ------------------------------------------------------------------- artwork
def draw_emblem(c, cx, cy, r, rings=9, highlight=6, ink=white, accent=GOLD_L,
                faint=None, ticks=True):
    faint = faint or Color(1, 1, 1, alpha=0.28)
    c.saveState()
    if ticks:
        c.setStrokeColor(Color(1, 1, 1, alpha=0.10))
        c.setLineWidth(0.5)
        for i in range(24):
            a = i * math.pi / 12
            c.line(cx + 0.94 * r * math.cos(a), cy + 0.94 * r * math.sin(a),
                   cx + 1.06 * r * math.cos(a), cy + 1.06 * r * math.sin(a))
    for i in range(rings):
        rr = r * (0.20 + 0.80 * (i + 1) / rings)
        on = (i + 1) == highlight
        c.setStrokeColor(accent if on else (ink if i % 3 == 0 else faint))
        c.setLineWidth(1.9 if on else 0.7)
        c.circle(cx, cy, rr, stroke=1, fill=0)
    c.setFillColor(ink)
    c.circle(cx, cy, r * 0.045, fill=1, stroke=0)
    # the marked point sits on the highlighted ring, at -45 degrees
    a = -math.pi / 4
    rr = r * (0.20 + 0.80 * highlight / rings)
    c.setFillColor(accent)
    c.circle(cx + rr * math.cos(a), cy + rr * math.sin(a), r * 0.022, fill=1, stroke=0)
    c.restoreState()


def cover(c, doc):
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    # faint grid of dots
    c.setFillColor(Color(1, 1, 1, alpha=0.07))
    for i in range(0, int(W), 18):
        for j in range(0, int(H), 18):
            c.circle(i, j, 0.45, fill=1, stroke=0)
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.9)
    c.rect(20, 20, W - 40, H - 40, fill=0, stroke=1)
    c.setStrokeColor(Color(1, 1, 1, alpha=0.18))
    c.setLineWidth(0.4)
    c.rect(24, 24, W - 48, H - 48, fill=0, stroke=1)

    c.setFillColor(GOLD_L)
    c.setFont("SansSB", 8.6)
    c.drawCentredString(W / 2, H - 74, "B E S H I N C H I   N A S H R")

    c.setFillColor(white)
    c.setFont("SansB", 40)
    c.drawCentredString(W / 2, H - 128, "BEKZODJON")
    c.setFillColor(GOLD)
    c.setFont("SansB", 40)
    c.drawCentredString(W / 2, H - 172, "THEORY")

    c.setStrokeColor(GOLD)
    c.setLineWidth(1.4)
    c.line(W / 2 - 90, H - 190, W / 2 + 90, H - 190)

    c.setFillColor(HexColor("#C9D2E8"))
    c.setFont("Serif", 13.4)
    c.drawCentredString(W / 2, H - 214, "Yadro va halqa")
    c.setFillColor(HexColor("#A9B4CE"))
    c.setFont("SerifI", 11.6)
    c.drawCentredString(W / 2, H - 235, "qoldiq aniqligi, isbotlar va o\u2018lchovlar")

    draw_emblem(c, W / 2, H / 2 - 16, 118, rings=9, highlight=6)

    c.setFillColor(white)
    c.setFont("SansM", 11.6)
    c.drawCentredString(W / 2, 168, "Xudoyberdiyev Bekzodjon Xamroqul o\u2018g\u2018li")
    c.setFillColor(HexColor("#8E9BB8"))
    c.setFont("Sans", 9.2)
    c.drawCentredString(W / 2, 146, "Toshkent · 2026")
    c.setStrokeColor(Color(1, 1, 1, alpha=0.16))
    c.setLineWidth(0.6)
    c.line(W / 2 - 60, 128, W / 2 + 60, 128)
    c.setFillColor(HexColor("#7C88A6"))
    c.setFont("Sans", 7.8)
    c.drawCentredString(W / 2, 110, "birinchi nashr 2024  ·  beshinchi nashr 2026")
    c.restoreState()


def inner_page(c, doc):
    c.saveState()
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.line(ML, H - 44, W - MR, H - 44)
    c.setFont("SansSB", 7.4)
    c.setFillColor(NAVY)
    c.drawString(ML, H - 39, "BEKZODJON THEORY")
    c.setFont("Sans", 7.4)
    c.setFillColor(MUTED)
    c.drawRightString(W - MR, H - 39, "Yadro va halqa · beshinchi nashr")
    c.setStrokeColor(RULE)
    c.line(ML, 40, W - MR, 40)
    c.setFont("SansM", 8.2)
    c.setFillColor(GREY)
    c.drawCentredString(W / 2, 27, str(doc.page))
    c.restoreState()


class Book(BaseDocTemplate):
    def __init__(self, path, **kw):
        super().__init__(path, pagesize=A4, leftMargin=ML, rightMargin=MR,
                         topMargin=TOP, bottomMargin=BOT, title="Bekzodjon Theory — beshinchi nashr",
                         author="Xudoyberdiyev Bekzodjon Xamroqul o\u2018g\u2018li",
                         subject="Yadro va halqa: qoldiq aniqligi, isbotlar va o\u2018lchovlar",
                         creator="Bekzodjon Theory build", **kw)
        frame = Frame(ML, BOT, CW, H - TOP - BOT, id="main",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[frame], onPage=cover),
            PageTemplate(id="body", frames=[frame], onPage=inner_page),
        ])
        self._seq = 0

    def _startBuild(self, *a, **kw):
        self._seq = 0          # keys must be stable across multiBuild passes
        return super()._startBuild(*a, **kw)

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style == "h1":
                self._seq += 1
                key = f"h{self._seq}"
                self.canv.bookmarkPage(key)
                txt = flowable.getPlainText()
                self.notify("TOCEntry", (1, txt, self.page, key))
                self.canv.addOutlineEntry(txt, key, level=0, closed=False)
            elif style == "part":
                key = f"p{self._seq}"
                self._seq += 1
                self.canv.bookmarkPage(key)
                txt = flowable.getPlainText()
                self.notify("TOCEntry", (0, txt, self.page, key))
                self.canv.addOutlineEntry(txt, key, level=0, closed=False)


# ------------------------------------------------------------------ figures
def _setup_mpl():
    for f in os.listdir(FONTS):
        if f.endswith(".ttf"):
            font_manager.fontManager.addfont(os.path.join(FONTS, f))
    plt.rcParams.update({
        "font.family": "IBM Plex Sans",
        "font.size": 8.6,
        "axes.titlesize": 9.4,
        "axes.labelsize": 8.6,
        "axes.edgecolor": "#9AA3B8",
        "axes.linewidth": 0.7,
        "axes.grid": True,
        "grid.color": "#E2E6F0",
        "grid.linewidth": 0.6,
        "xtick.color": "#4A5268",
        "ytick.color": "#4A5268",
        "xtick.labelsize": 7.8,
        "ytick.labelsize": 7.8,
        "legend.frameon": False,
        "legend.fontsize": 7.8,
        "figure.dpi": 220,
        "savefig.dpi": 220,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def _save(fig, name):
    path = os.path.join(FIG, name)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return path


def fig_residual():
    d = np.logspace(-9, math.log10(0.5), 500)
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    ax.loglog(d, 2.0 ** -25 / d, color="#9AA3B8", lw=1.6, ls="--",
              label="float32 chegarasi  $2^{-25}/d$")
    ax.loglog(d, np.full_like(d, 2.0 ** -24), color=GOLD_H,
              lw=2.4, label="BZT-R32 chegarasi  $2^{-24}$")
    rows = R["residual"]
    xs = [10 ** (int(r["decade"].split("..")[0].replace("1e", "")) + 0.5) for r in rows]
    ax.loglog(xs, [max(r["f32_median"], 1e-9) for r in rows], "o", ms=4.2,
              color="#2C5C9E", label="float32, o‘lchangan mediana")
    ax.loglog(xs, [max(r["ring_median"], 1e-9) for r in rows], "s", ms=3.6,
              color="#B9862B", label="BZT-R32, o‘lchangan mediana")
    ax.set_xlabel("d = chegaragacha masofa")
    ax.set_ylabel("nisbiy xato  |x̂ − x| / d")
    ax.set_xlim(1e-9, 0.5)
    ax.set_ylim(1e-9, 2)
    ax.axhline(1.0, color="#C0392B", lw=0.8, ls=":")
    ax.text(1.2e-9, 1.25, "100% xato", color="#C0392B", fontsize=7.4)
    ax.legend(loc="lower left", ncol=2, handlelength=1.8)
    ax.set_title("Qoldiqqa nisbatan xato: float32 1/d qonuni, BZT-R32 tekis", loc="left")
    return _save(fig, "residual.png")


def fig_key():
    x = np.linspace(0, 1, 4001)[:-1]
    keys = np.array([ring_key(v) for v in x], dtype=float)
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.5), gridspec_kw={"width_ratios": [1.55, 1]})
    a.plot(x, keys / keys.max(), color="#2C5C9E", lw=1.8)
    a.set_xlabel("x")
    a.set_ylabel("kalit (normallashgan)")
    a.set_title("Tartib kaliti monoton", loc="left")
    a.axvline(0.5, color=GOLD_H, lw=1.0, ls="--")
    a.text(0.515, 0.08, "x = 0.5\nshoxobchalar tutashadi", fontsize=7.2, color="#8A6A1E")
    ds = [2.0 ** -50 + k * 2.0 ** -64 for k in range(16)]
    xs = [1.0 - d for d in ds]
    keys2 = [ring_key_pair(1, d) for d in ds]
    b.scatter([0] * 16, [1.0] * 16, s=26, color="#9AA3B8", label="float64: 1 ta qiymat")
    b.scatter([1] * 16, np.array(keys2) / max(keys2), s=26, color="#B9862B",
              label="halqa kaliti: 16 ta")
    b.set_xticks([0, 1])
    b.set_xticklabels(["binary64\nx = 1 − d", "BZT kaliti\n(shoxobcha, d)"])
    b.set_yticks([])
    b.set_ylim(0.985, 1.02)
    b.set_title("Qoldiq $2^{-64}$ gacha saqlanadi", loc="left")
    b.legend(loc="lower center")
    return _save(fig, "key.png")


def fig_comp():
    rows = {k: v for k, v in R["compression"].items() if isinstance(v, list)}
    names = list(rows)
    fig, ax = plt.subplots(figsize=(7.0, 2.7))
    idx = np.arange(len(names))
    w = 0.26
    vals = np.array([rows[k][:3] for k in names])
    ax.bar(idx - w, vals[:, 0], w, color="#2C5C9E", label="4 bitli kvantlash")
    ax.bar(idx, vals[:, 1], w, color="#B9862B", label="4 bit + zlib")
    ax.bar(idx + w, [rows[k][3] for k in names], w, color="#9AA3B8", label="yo‘qotishsiz zlib")
    ax.set_yscale("log")
    ax.set_xticks(idx)
    ax.set_xticklabels(names)
    ax.set_ylabel("siqish nisbati (×)")
    ax.axhline(1.0, color="#C0392B", lw=0.7, ls=":")
    for i, v in enumerate(vals[:, 1]):
        ax.text(i, v * 1.12, f"{v:.0f}×", ha="center", fontsize=7.2, color="#8A6A1E")
    ax.legend(ncol=3, loc="upper left")
    ax.set_title("1 000 000 float32 son: hajm", loc="left")
    return _save(fig, "comp.png")


def fig_pack():
    p4 = R["pack"]["4"]
    p1 = R["pack"]["1"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.6))
    names = ["nusxa\n(memcpy)", "sodda\n(v4.0)", "128-bit", "32-bit\nbufer"]
    v4 = [p4["gval_copy"], p4["gval_pack_naive"], p4["gval_pack_u128"], p4["gval_pack_buf"]]
    v1 = [p1["gval_copy"], p1["gval_pack_naive"], p1["gval_pack_u128"], p1["gval_pack_buf"]]
    idx = np.arange(4)
    a.bar(idx - 0.19, v1, 0.38, color="#9AA3B8", label="1 oqim")
    a.bar(idx + 0.19, v4, 0.38, color="#2C5C9E", label="4 oqim")
    a.set_xticks(idx)
    a.set_xticklabels(names)
    a.set_ylabel("Gqiymat/s")
    a.set_title("30-bitli packing tezligi", loc="left")
    a.legend()
    a.set_ylim(0, max(v4) * 1.18)
    for i, v in enumerate(v4):
        a.text(i + 0.19, v * 1.02, f"{v:.2f}", ha="center", fontsize=7.0)
    u = [p4["gval_unpack_naive"], p4["gval_unpack_u128"], p4["gval_unpack_buf"]]
    b.bar(np.arange(3), u, 0.5, color=["#9AA3B8", "#7FA0C8", "#B9862B"])
    b.set_xticks(np.arange(3))
    b.set_xticklabels(["sodda", "128-bit", "32-bit bufer"])
    b.set_ylabel("Gqiymat/s")
    b.set_title("Unpacking (4 oqim)", loc="left")
    for i, v in enumerate(u):
        b.text(i, v * 1.02, f"{v:.2f}", ha="center", fontsize=7.2)
    b.set_ylim(0, max(u) * 1.2)
    return _save(fig, "pack.png")


def fig_science():
    S = R["science"]
    keys = [("math", "$1-10^{-10}$"), ("lhc", "LHC: 1 − β"), ("grav", "gravitatsiya"),
            ("neuro", "sinaps"), ("dna", "DNK"), ("ai", "softmax")]
    names = [k[1] for k in keys]
    f32 = [max(S[k[0]]["f32"], 1e-9) for k in keys]
    rng_ = [max(S[k[0]]["ring"], 1e-9) for k in keys]
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    idx = np.arange(len(names))
    ax.barh(idx + 0.19, f32, 0.36, color="#9AA3B8", label="float32")
    ax.barh(idx - 0.19, rng_, 0.36, color="#B9862B", label="BZT-R32")
    ax.set_xscale("log")
    ax.set_yticks(idx)
    ax.set_yticklabels(names)
    ax.set_xlabel("nisbiy xato  |x̂ − x| / d  (logarifmik shkala)")
    ax.axvline(1.0, color="#C0392B", lw=0.8, ls=":")
    ax.legend(loc="lower right")
    ax.set_title("Olti fan misoli: qoldiq qanchalik aniq saqlanadi", loc="left")
    return _save(fig, "science.png")


def fig_frame():
    rows = R["frame"]
    names = list(rows)
    fig, ax = plt.subplots(figsize=(7.0, 2.7))
    idx = np.arange(len(names))
    w = 0.2
    ax.bar(idx - 1.5 * w, [rows[k]["bytes_uint32"] / 1e6 for k in names], w,
           color="#C9CFDD", label="uint32")
    ax.bar(idx - 0.5 * w, [rows[k]["bytes_global"] / 1e6 for k in names], w,
           color="#2C5C9E", label="BZT-F, bitta baza")
    ax.bar(idx + 0.5 * w, [rows[k]["bytes_block"] / 1e6 for k in names], w,
           color="#B9862B", label="BZT-F, 1024 talik blok")
    ax.bar(idx + 1.5 * w, [rows[k]["bytes_zlib32"] / 1e6 for k in names], w,
           color="#9AA3B8", label="zlib (uint32 baytlari)")
    ax.set_xticks(idx)
    ax.set_xticklabels(names, fontsize=7.6)
    ax.set_ylabel("megabayt")
    ax.legend(ncol=4, loc="upper center", fontsize=7.2)
    ax.set_ylim(0, max(rows[k]["bytes_uint32"] for k in names) / 1e6 * 1.22)
    ax.set_title("1 000 000 butun son: to‘liq fayl hajmi", loc="left")
    return _save(fig, "frame.png")


def fig_bits():
    fig, ax = plt.subplots(figsize=(7.0, 1.6))
    ax.set_xlim(0, 34)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.grid(False)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    marks = [(13, "13 bit\nbirinchi nashr da’vosi", "#C0392B"),
             (20, "20 bit\n1e−6 aniqlik", "#5B6478"),
             (math.log2(10 ** 9), "29.90 bit\nentropiya chegarasi", "#2C5C9E"),
             (30, "30 bit\nBZT-30", "#B9862B"),
             (32, "32 bit\nkonteyner", "#9AA3B8")]
    ax.plot([0, 34], [0.5, 0.5], color="#C9CFDD", lw=1.2)
    for i in range(0, 35):
        h = 0.10 if i % 5 else 0.18
        ax.plot([i, i], [0.5 - h, 0.5 + h], color="#C9CFDD", lw=0.7)
    for i, (v, lab, col) in enumerate(marks):
        ax.plot([v, v], [0.18, 0.82], color=col, lw=1.6)
        ax.plot([v], [0.5], "o", color=col, ms=5)
        ax.text(v, 0.10 if i % 2 else 0.88, lab, color=col, fontsize=7.0,
                ha="center", va="top" if i % 2 else "bottom")
    ax.set_xticks(range(0, 35, 2))
    ax.set_xlabel("bit soni", labelpad=-2)
    return _save(fig, "bits.png")


def fig_grid():
    fig, ax = plt.subplots(figsize=(3.3, 2.0))
    ax.set_xlim(-0.2, 6.2)
    ax.set_ylim(-0.6, 5.2)
    ax.axis("off")
    for r in range(5):
        for c in range(6):
            i = r * 6 + c
            ax.add_patch(plt.Rectangle((c, 4 - r), 0.94, 0.94, fill=True,
                                       facecolor="#F3F5FB" if (i // 3) % 2 else "#E7ECF8",
                                       edgecolor="#B9C1D4", lw=0.7))
            ax.text(c + 0.47, 4 - r + 0.47, str(i), ha="center", va="center",
                    fontsize=6.4, color="#2C5C9E")
    ax.text(3, -0.35, "5 × 6 = 30 katak = 30 bit = $2^{30}$ holat", ha="center", fontsize=7.4)
    return _save(fig, "grid.png")


def fig_threshold():
    T = R["threshold"]
    bands = T["bands"]
    fig, ax = plt.subplots(figsize=(7.0, 2.4))
    idx = np.arange(len(bands))
    w = 0.2
    for j, (k, lab, col) in enumerate([("0.9", "chegara 0.9", "#C9CFDD"),
                                      ("0.99", "chegara 0.99", "#9AA3B8"),
                                      ("0.999", "chegara 0.999", "#5B6478"),
                                      ("two_sided", "ikki tomonlama (BZT-R32)", "#B9862B")]):
        ax.bar(idx + (j - 1.5) * w, T[k], w, color=col, label=lab)
    ax.set_yscale("log")
    ax.set_xticks(idx)
    ax.set_xticklabels(bands)
    ax.set_ylabel("eng katta nisbiy xato")
    ax.set_xlabel("d oralig‘i")
    ax.legend(ncol=2, fontsize=7.2)
    ax.set_title("Bir tomonlama halqada chegara tanlovi muammoni yechmaydi", loc="left")
    return _save(fig, "threshold.png")


# --------------------------------------------------------------- page pieces
PART = ParagraphStyle("part", fontName="SansB", fontSize=27, leading=31, textColor=NAVY)
KICK = ParagraphStyle("kick", fontName="SansSB", fontSize=8.4, leading=11, textColor=GOLD)
NOTE_STYLE = ParagraphStyle("note", parent=BODY, fontSize=8.9, leading=12.6, textColor=GREY)


def chapter(kicker, title, lead=None):
    out = [Spacer(1, 6), P(kicker, KICK), P(title, H1),
           HRFlowable(width="100%", color=GOLD, thickness=1.6, spaceBefore=5, spaceAfter=11)]
    if lead:
        out.append(P(lead, LEAD))
    return out


def part_page(num, title, intro, items=None):
    out = [Spacer(1, 112),
           P(f"{num} QISM", ParagraphStyle("pk", fontName="SansSB", fontSize=8.8,
                                           leading=11, textColor=GOLD)),
           Spacer(1, 4),
           P(title, PART),
           Spacer(1, 8),
           HRFlowable(width="30%", color=GOLD, thickness=2, hAlign="LEFT", spaceAfter=14),
           P(intro, ParagraphStyle("pi", parent=LEAD, fontSize=10.6, leading=16.4))]
    if items:
        out.append(Spacer(1, 18))
        for i, it in enumerate(items, 1):
            out.append(Paragraph(
                f'<font color="#B9862B" name="SansSB" size="8">{i:02d}</font>&nbsp;&nbsp;&nbsp;{it}',
                ParagraphStyle("pli", fontName="Sans", fontSize=9.6, leading=15.6,
                               textColor=GREY, leftIndent=0)))
    out.append(PageBreak())
    return out


def figure(path, caption, width=CW, ratio=None):
    from PIL import Image as PILImage
    with PILImage.open(path) as im:
        w, h = im.size
    return KeepTogether([Image(path, width=width, height=width * h / w), P(caption, CAP)])


# ===========================================================  front matter
def front_matter():
    m = R["meta"]
    s = [NextPageTemplate("body"), PageBreak()]

    # ---- title page
    s += [Spacer(1, 58),
          P("XUDOYBERDIYEV BEKZODJON XAMROQUL O‘G‘LI",
            ParagraphStyle("tp1", fontName="SansSB", fontSize=8.2, leading=11,
                           textColor=GOLD, alignment=TA_CENTER)),
          Spacer(1, 26),
          P("Yadro va halqa",
            ParagraphStyle("tp2", fontName="SerifSB", fontSize=34, leading=40,
                           textColor=NAVY, alignment=TA_CENTER)),
          Spacer(1, 8),
          P("qoldiq aniqligi, isbotlar va o‘lchovlar",
            ParagraphStyle("tp3", fontName="SerifI", fontSize=14, leading=20,
                           textColor=GREY, alignment=TA_CENTER)),
          Spacer(1, 20),
          HRFlowable(width="22%", color=GOLD, thickness=1.4, hAlign="CENTER", spaceAfter=20),
          P("Bekzodjon Theory", ParagraphStyle("tp4", fontName="SansB", fontSize=15,
                                               leading=19, textColor=NAVY,
                                               alignment=TA_CENTER)),
          Spacer(1, 6),
          P("beshinchi nashr", ParagraphStyle("tp5", fontName="Sans", fontSize=10.4,
                                              leading=14, textColor=GREY,
                                              alignment=TA_CENTER)),
          Spacer(1, 210),
          P("Toshkent · 2026", ParagraphStyle("tp6", fontName="SansM", fontSize=9.6,
                                              leading=13, textColor=INK,
                                              alignment=TA_CENTER)),
          PageBreak()]

    # ---- about this edition
    s += chapter("NASH HAQIDA", "Bu nashrda nima o‘zgardi",
                 "Beshinchi nashr avvalgi to‘rt nashrning ustiga qurilgan, lekin undan "
                 "bir narsa bilan keskin farq qiladi: bu yerda har bir raqam shu kitob "
                 "uchun yozilgan dastur tomonidan qaytadan hisoblangan.")
    s += [P("Men avvalgi nashrlarda o‘z g‘oyamni himoya qilishga shoshilganman. Bu safar "
            "teskari yo‘l tutdim: avval o‘lchov yozdim, keyin matnni unga mosladim. "
            "Natijada ba’zi da’volar kuchaydi, ba’zilari butunlay tushib qoldi. "
            "Kitobning oxirgi bobida rad etilgan da’volar ro‘yxati bor — men ularni "
            "yashirmayman, chunki xato tan olingan joyda nazariya ishonchli bo‘ladi.")]
    rows = [["Bo‘lim", "Beshinchi nashrdagi holat"],
            ["Format", "BZT-R32: ikki tomonlama yozuv; belgi biti «tomon» bayrog‘i bo‘ldi"],
            ["Asosiy isbot", "Optimal chegara d = 0.5 — nazariy isbot va o‘lchov bilan tasdiq"],
            ["Yangi teorema", "Qoldiqni aynan tiklash sharti (d &lt; 2⁻²⁹) va tartib kaliti"],
            ["Yangi o‘lchov", "9 ta jadval, 8 ta rasm, 13 ta avtomatik test"],
            ["Tezlik", f"30-bitli packer {R['pack']['4']['speedup_pack_buf']:.0f} barobar "
                       "tezlashtirildi (C++, 32-bit bufer)"],
            ["Umumlashtirish", "BZT-F: ixtiyoriy butun oraliq uchun frame-of-reference formati"],
            ["Ochiq savollar", "11 savolga yozma javob: isbot, o‘lchov yoki «ochiq» deb belgilandi"],
            ["Xatolar", "Uchta eski xato tuzatildi, o‘nta da’vo rasman qaytarib olindi"]]
    s += [table(rows, [0.22, 0.78], highlight=None), Spacer(1, 10)]

    s += [P("Qanday tekshirilgan", H2),
          P("Barcha sonlar <font name='Mono' size='8.6'>exp/run_all.py</font> skripti "
            "tomonidan hisoblanadi va <font name='Mono' size='8.6'>out/results5.json</font> "
            "fayliga yoziladi; kitob matni shu fayldan o‘qiydi. Ya’ni kitobdagi jadvalni "
            "qo‘lda o‘zgartirib bo‘lmaydi — u hisob natijasining ko‘rinishi. "
            "O‘lchovlar bitta ish stansiyasida bajarilgan:"),
          table([["Parametr", "Qiymat"],
                 ["Protsessor", m["cpu"]],
                 ["Mantiqiy oqimlar", str(m["cores"])],
                 ["Operatsion tizim", m["platform"]],
                 ["Python / NumPy", f"{m['python']} / {m['numpy']}"],
                 ["Tasodifiy urug‘", str(m["seed"])],
                 ["Sana", m["date"]]], [0.3, 0.7]),
          Spacer(1, 8),
          P("Bu yerda superkompyuter natijasi yo‘q va bo‘lishi ham mumkin emas: men klaster "
            "hisobiga ega emasman. Shuning uchun kitobda «lokal o‘lchov», «nazariy chegara» va "
            "«hali tekshirilmagan» tushunchalari qat’iy ajratilgan. Har bir jadvalning "
            "sarlavhasida qaysi turga tegishli ekani yozilgan."),
          callout("<b>O‘quvchi uchun asosiy ogohlantirish.</b> Bu kitob BZT ni universal "
                  "siqish algoritmi deb e’lon qilmaydi. U qoldiq aniqligini qayta taqsimlaydigan "
                  "32-bitli formatni, uning isbotlarini va qayerda foyda berishini o‘lchaydi. "
                  "Fayl hajmi kamaymaydi — buni 9-bobdagi o‘lchov ko‘rsatadi.")]
    s += [PageBreak()]

    # ---- TOC
    s += [P("Mundarija", ParagraphStyle("toc", parent=H1, spaceAfter=3)),
          HRFlowable(width="100%", color=GOLD, thickness=1.6, spaceAfter=9)]
    toc = TableOfContents()
    toc.tableStyle = TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("TOPPADDING", (0, 0), (-1, -1), 0),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                 ("RIGHTPADDING", (0, 0), (-1, -1), 0)])
    toc.levelStyles = [
        ParagraphStyle("t0", fontName="SansSB", fontSize=9.4, leading=17,
                       textColor=NAVY, spaceBefore=4, spaceAfter=0),
        ParagraphStyle("t1", fontName="Serif", fontSize=9.2, leading=11.9,
                       textColor=INK, leftIndent=14, firstLineIndent=0, spaceBefore=1)]
    toc.dotsMinLevel = 0
    s += [toc, PageBreak()]

    # ---- preface
    s += chapter("MUQADDIMA", "Nima uchun beshinchi nashr",
                 "To‘rt nashr davomida men bitta narsani o‘rgandim: g‘oyani himoya qilishdan "
                 "ko‘ra uni o‘lchash foydaliroq.")
    s += [P("Birinchi nashrda men «yadro va halqa» modelini taklif qildim va unga katta umid "
            "bog‘ladim. Ikkinchi nashrda hisob-kitob qildim va o‘z da’volarimning bir qismini "
            "rad etdim. Uchinchi nashrda kod yozdim, to‘rtinchisida boshqa odamlarning "
            "ishlarini tekshirdim. Bu nashrda esa men uzoq vaqt javobsiz qolgan savolga "
            "javob berishga urindim: <i>bu g‘oyada o‘lchov bilan ushlab bo‘ladigan nima bor?</i>"),
          P("Javob ikki qismdan iborat va men uni boshidanoq aytib qo‘yaman. Bor narsa — "
            "<b>qoldiq aniqligi</b>: son birlikka qanchalik yaqin bo‘lsa, uni saqlash uchun "
            "ketadigan nisbiy xato shunchalik kichik bo‘ladi va bu xato chegarasi masofaga "
            "bog‘liq bo‘lmaydi. Yo‘q narsa — <b>universal siqish</b>: bir xil hajmdagi "
            "ma’lumotni kamroq bitga sig‘dirib bo‘lmaydi, buning uchun axborot nazariyasi "
            "ruxsat bermaydi."),
          P("Shu ikki gap orasida butun kitob joylashgan. Men o‘quvchini matematik "
            "aniqlikdan qo‘rqitmoqchi emasman: har bir isbot bir necha satrdan iborat, har bir "
            "jadval bitta buyruq bilan qayta hosil bo‘ladi. Agar biror joyda men adashgan "
            "bo‘lsam, o‘quvchi buni o‘zi tekshira oladi — kitob shunday yozilgan."),
          P("Beshinchi nashrning asosiy yangiligi — <b>ikki tomonlama yozuv</b>. Avvalgi "
            "nashrlarda halqa faqat birlik tomonda ochilardi, ya’ni son birlikka yaqin "
            "bo‘lganda aniqlik oshardi. Bu nashrda halqa nolga ham ochiladi. Buning uchun "
            "qo‘shimcha bit kerak bo‘lmadi: float32 ning ishlatilmayotgan belgi biti «tomon» "
            "bayrog‘iga aylandi. Shu bitta kuzatuv butun kitobning markazida turadi."),
          P("Ikkinchi yangilik — savolning o‘zi o‘zgardi. Uch nashr davomida men «halqa "
            "chegarasi 0.9, 0.99 yoki 0.999 bo‘lishi kerakmi?» deb so‘rab yurganman. "
            "Bu noto‘g‘ri savol ekan. To‘g‘ri javob: chegara 0.5 da, va u yerda chegara "
            "tushunchasining o‘zi yo‘qoladi, chunki yozuv ikki tomonga ochiladi. "
            "Buni 3-bobda isbotlayman, 12-bobda esa eski savolning o‘lchov bilan qanday "
            "yopilganini ko‘rsataman."),
          P("Uchinchi yangilik — tezlik. To‘rtinchi nashrning 30-bitli packer’i bir soniyada "
            f"0.16 milliard qiymat qayta ishlardi. Men uni 32-bitli bufer bilan qayta yozdim: "
            f"{R['pack']['4']['gval_pack_buf']:.2f} milliard qiymat, ya’ni "
            f"{R['pack']['4']['speedup_pack_buf']:.0f} barobar tez. Endi packing xotirani "
            "ko‘chirish tezligiga yaqinlashdi va «sekin, shuning uchun foydasiz» degan e’tiroz "
            "o‘z kuchini yo‘qotadi."),
          P("Va nihoyat, men bir narsani tan olishim kerak. Ushbu nazariya yangi arifmetika "
            "yaratmaydi. U sonni boshqacha <i>saqlaydi</i>, boshqacha <i>hisoblamaydi</i>. "
            "Shu sababli uning ilmiy qiymati «yangi matematika»da emas, balki aniq o‘lchangan "
            "uchta narsada: qoldiq aniqligining isbotlangan chegarasi, tartib kaliti va "
            "qayerda foyda berishini ko‘rsatadigan xarita. 14-bobda men bu haqda ochiq "
            "gapiraman.")]
    s += [PageBreak()]
    return s


class BitWord(Flowable):
    """32-bit word diagram: side | exponent | mantissa."""

    def __init__(self, width=CW, highlight=None):
        super().__init__()
        self.width = width
        self.height = 58
        self.highlight = highlight

    def draw(self):
        c = self.canv
        cw = self.width / 32.0
        groups = [(0, 1, "tomon", GOLD_L, "s"), (1, 8, "daraja  k", HexColor("#CFDDF2"), "k"),
                  (9, 23, "mantissa  y", HexColor("#EDF1F9"), "y")]
        for start, count, label, colour, _ in groups:
            for i in range(start, start + count):
                c.setFillColor(colour)
                c.setStrokeColor(HexColor("#C6CCDC"))
                c.setLineWidth(0.4)
                c.rect(i * cw + 0.6, 20, cw - 1.2, 24, fill=1, stroke=1)
            c.setFillColor(GREY)
            c.setFont("SansSB", 6.4)
            c.drawCentredString((start + count / 2) * cw, 9, label)
        c.setFillColor(MUTED)
        c.setFont("Sans", 5.8)
        for i in range(32):
            c.drawCentredString((i + 0.5) * cw, 47, str(31 - i))
        c.setStrokeColor(GOLD)
        c.setLineWidth(1.1)
        c.line(cw, 16, cw, 20)
        c.setStrokeColor(HexColor("#8FA6C8"))
        c.line(9 * cw, 16, 9 * cw, 20)


def fig_rings():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.1),
                               gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.28})
    # left: the unit interval with two shaded ends
    a.set_xlim(-0.02, 1.02)
    a.set_ylim(0, 1)
    a.axis("off")
    a.add_patch(plt.Rectangle((0, 0.42), 1, 0.18, facecolor="#F3F5FB",
                              edgecolor="#B9C1D4", lw=0.8))
    a.add_patch(plt.Rectangle((0, 0.42), 0.10, 0.18, facecolor="#E8C77A", edgecolor="none"))
    a.add_patch(plt.Rectangle((0.90, 0.42), 0.10, 0.18, facecolor="#9FB6D8", edgecolor="none"))
    a.annotate("", xy=(0, 0.72), xytext=(0.10, 0.72),
               arrowprops=dict(arrowstyle="<->", color="#8A6A1E", lw=1.0))
    a.text(0.05, 0.76, "d = x", ha="center", fontsize=7.4, color="#8A6A1E")
    a.annotate("", xy=(1.0, 0.72), xytext=(0.90, 0.72),
               arrowprops=dict(arrowstyle="<->", color="#2C5C9E", lw=1.0))
    a.text(0.95, 0.76, "d = 1 − x", ha="center", fontsize=7.4, color="#2C5C9E")
    a.text(0.5, 0.50, "tana", ha="center", fontsize=7.4, color="#4A5268")
    a.text(0.0, 0.90, "n", fontsize=8.4, ha="center", color="#12161F")
    a.text(1.0, 0.90, "n + 1", fontsize=8.4, ha="center", color="#12161F")
    a.text(0.5, 0.18, "f = kasr qismi,  d = chegaragacha masofa",
           ha="center", fontsize=7.2, color="#5B6478")
    # right: nested rings on a log axis
    b.set_xscale("log")
    b.set_xlim(1e-3, 0.5)
    b.set_ylim(0, 1)
    b.axis("off")
    for lo, hi, col, lab in [(1e-1, 0.5, "#E8C77A", "H₁"),
                             (1e-2, 1e-1, "#D8A94B", "H₂"),
                             (1e-3, 1e-2, "#B9862B", "H₃")]:
        b.add_patch(plt.Rectangle((lo, 0.42), hi - lo, 0.18, facecolor=col,
                                  edgecolor="white", lw=0.8, alpha=0.9))
        b.text(math.sqrt(lo * hi), 0.51, lab, ha="center", fontsize=7.2, color="#3A2A08")
    b.text(1e-1, 0.31, "0.1", ha="center", fontsize=6.8, color="#5B6478")
    b.text(1e-2, 0.31, "0.01", ha="center", fontsize=6.8, color="#5B6478")
    b.text(1e-3, 0.31, "0.001", ha="center", fontsize=6.8, color="#5B6478")
    b.annotate("d kamayadi", xy=(1.2e-3, 0.80), xytext=(0.09, 0.80), fontsize=7.2,
               color="#12161F", va="center", arrowprops=dict(arrowstyle="->", color="#8A93A8", lw=0.8))
    b.text(0.02, 0.68, "halqalar (log shkala)", fontsize=7.2, color="#5B6478", ha="left")
    return _save(fig, "rings.png")


def part1():
    ex = []
    for x in (0.125, 0.75, 0.9999999):
        ex.append((x, RING.split(x)[1], RING.encode(x)))
    s = part_page("I", "Model",
                  "Avval atamalar. Men bir sonni ikki qismga ajrataman va shu "
                  "bo‘linishdan format quraman. Bu qismda hech qanday o‘lchov yo‘q — "
                  "faqat ta’riflar va ularning birinchi natijalari.",
                  ["Sonning ikki qismi: yadro, kasr va qoldiq",
                   "O‘ttiz ikki bitning yangi ishi: BZT-R32",
                   "Chegara qayerda bo‘lishi kerak: 0.5 teoremasi"])

    # ---------------- 1
    s += chapter("BOB 1 · MODEL", "Sonning ikki qismi",
                 "Har qanday haqiqiy sonni butun qism va kasr qismga ajratish mumkin. "
                 "Bu maktab matematikasi. Lekin shu bo‘linishdan saqlash formatini qurish "
                 "mumkinligi haqidagi fikr meni to‘rt nashr davomida band qilib keladi.")
    s += [P("Sonni <b>x</b> deb belgilayman. Uning yadrosi <b>n</b> — butun qismi, "
            "kasr qismi esa <b>f</b>:"),
          P("x = n + f, &nbsp;&nbsp; n = ⌊x⌋, &nbsp;&nbsp; 0 ≤ f &lt; 1.",
            ParagraphStyle("eq", parent=BODY, fontName="SerifI", alignment=TA_CENTER,
                           fontSize=10.6, spaceBefore=2, spaceAfter=10)),
          P("Endi men uchinchi kattalikni kiritaman: <b>chegaragacha masofa</b>"),
          P("d = 1 − f.", ParagraphStyle("eq2", parent=BODY, fontName="SerifI",
                                         alignment=TA_CENTER, fontSize=10.6,
                                         spaceBefore=0, spaceAfter=10)),
          P("d — son keyingi butun songa qanchalik yaqin ekanini o‘lchaydi. Agar x = 2.99 "
            "bo‘lsa, n = 2, f = 0.99, d = 0.01: son 3 dan bir foiz uzoqlikda. "
            "Agar x = 2.5 bo‘lsa, d = 0.5: son ikki butun sonning o‘rtasida."),
          P("Nega men aynan shu kattalikni ajratib oldim? Chunki fan va texnikada "
            "ko‘p o‘lchanadigan narsa aynan d bo‘ladi. Yorug‘lik tezligiga yaqin "
            "zarrachaning 1 − v/c qiymati, bir sutkadagi vaqt sekinlashuvi, "
            "neyroning so‘nish koeffitsiyenti, kvant algoritmining muvaffaqiyatsizlik "
            "ehtimoli — bularning hammasi birlikdan kichik masofa. Bu sonlar birlik "
            "yaqinida yashaydi va aynan shu yerda oddiy suzuvchi nuqta formati eng ko‘p "
            "aniqlikni yo‘qotadi. Buni 6-bobda o‘lchov bilan ko‘rsataman."),
          P("Halqalar", H2),
          P("d ning kattaligiga qarab sonlarni guruhlarga ajrataman. k-halqa deb "
            "quyidagi oraliqni atayman:"),
          P("H<sub>k</sub> = (1 − 10<sup>−k</sup>, 1 − 10<sup>−(k+1)</sup>], &nbsp;&nbsp; k = 1, 2, 3, …",
            ParagraphStyle("eq3", parent=BODY, fontName="SerifI", alignment=TA_CENTER,
                           fontSize=10.4, spaceBefore=2, spaceAfter=8)),
          P("Ya’ni H<sub>1</sub> = (0.9, 0.99], H<sub>2</sub> = (0.99, 0.999] va hokazo. "
            "Birinchi halqadagi sonlar chegaradan o‘n barobar, ikkinchi halqadagilar yuz "
            "barobar uzoqda. Halqa raqami k — bu masofaning o‘nlik darajasi. "
            "Shu sababli halqa raqamini saqlash uchun ko‘p bit kerak emas: k ning o‘zi "
            "ham sonning kattaligiga teskari bog‘liq."),
          figure(fig_rings(),
                 "1-rasm. Kasr o‘qida ikkita halqa: chapda nolga, o‘ngda birlikka yaqin sonlar. "
                 "Beshinchi nashrda qoldiq ikkala tomonda ham o‘lchanadi."),
          P("Halqa nima emas", H2)]
    s += bullets([
        "<b>Yangi sanoq sistemasi emas.</b> Sonning qiymati o‘zgarmaydi, faqat uni qanday "
        "yozib qo‘yishimiz o‘zgaradi.",
        "<b>Siqish algoritmi emas.</b> Bitlar soni kamaymaydi. Buni 5-bobda isbotlayman "
        "va 9-bobda o‘lchov bilan tasdiqlayman.",
        "<b>Yangi arifmetika emas.</b> Qo‘shish, ko‘paytirish, taqqoslash — hammasi oddiy "
        "suzuvchi nuqta qoidalari bilan bajariladi. Format faqat saqlash bosqichida ishlaydi.",
    ])
    s += [P("Bu uchtasini boshidanoq aytib qo‘yishimning sababi bor: avvalgi nashrlarda "
            "o‘quvchilar va sharhlovchilar aynan shu joyda meni tushunmagan. Ular «yangi "
            "sanoq sistemasi» deb o‘ylashgan va haqli savol berishgan — unda qo‘shish "
            "qanday ishlaydi? Javob: qo‘shish o‘zgarmaydi. O‘zgaradigan narsa — qaysi "
            "xato turini kichik qilishimiz."),
          P("Yagona ta’rif", H2),
          P("Kitob davomida menga faqat bitta ta’rif kerak bo‘ladi. Uni shu yerda "
            "qat’iy yozib qo‘yaman, chunki keyingi barcha isbotlar shunga tayanadi."),
          callout("<b>Ta’rif 1.1 (halqali yozuv).</b> x ∈ [0, 1) sonining halqali yozuvi — "
                  "shunday (s, d) juftlikki, s ∈ {0, 1}, 0 ≤ d ≤ 0.5 va<br/>"
                  "&nbsp;&nbsp;&nbsp;&nbsp;s = 0 bo‘lsa x = d, &nbsp;&nbsp; s = 1 bo‘lsa x = 1 − d.<br/>"
                  "s ni <i>tomon</i>, d ni <i>qoldiq</i> deb atayman."),
          P("Ta’rifdagi 0.5 chegarasi tasodifiy emas. U sonning eng yaqin chegaraga "
            "bo‘lgan masofasini bildiradi: har qanday x uchun d = min(x, 1 − x). "
            "3-bobda bu tanlovning majburiy ekanini isbotlayman."),
          PageBreak()]

    # ---------------- 2
    s += chapter("BOB 2 · FORMAT", "O‘ttiz ikki bitning yangi ishi",
                 "Beshinchi nashrning markaziy g‘oyasi shu bobda. U juda oddiy, shuning "
                 "uchun avval oddiy ekanini tan olaman: men float32 ning ishlatilmayotgan "
                 "bitta bitini boshqa ishga sarflayman.")
    s += [P("IEEE 754 standartidagi 32-bitli son uch maydondan iborat: bitta belgi biti, "
            "sakkiz bitli daraja va yigirma uch bitli mantissa. Musbat sonlar uchun belgi "
            "biti doim nol bo‘ladi. [0, 1) oralig‘ida ishlaydigan dastur uchun bu bit "
            "butunlay behuda ketadi — u hech qanday axborot tashimaydi."),
          BitWord(),
          P("2-rasm. BZT-R32 so‘zi: belgi biti «tomon» bayrog‘iga aylandi, qolgan yigirma "
            "bir bit o‘z joyida.", CAP),
          P("Men shu bitni <b>tomon</b> deb nomladim. s = 0 bo‘lsa, son pastki yarimda "
            "(x = d), s = 1 bo‘lsa yuqori yarimda (x = 1 − d). Qolgan bitlar "
            "o‘zgarmaydi: ular endi x ni emas, <b>d ni</b> saqlaydi."),
          P("Kodlash va tiklash", H2),
          code("def encode(x):                       # x, [0, 1) oralig‘ida\n"
               "    side = 0 if x &lt;= 0.5 else 1\n"
               "    dist = x if side == 0 else 1.0 - x\n"
               "    return (side &lt;&lt; 31) | (f32_bits(dist) &amp; 0x7FFFFFFF)\n"
               "\n"
               "def decode(code):\n"
               "    dist = bits_f32(code &amp; 0x7FFFFFFF)\n"
               "    return dist if not (code &amp; 0x80000000) else 1.0 - dist"),
          P("Mana shu ikki funksiya butun format. Ularda yangi arifmetika yo‘q: "
            "ichkarida oddiy float32 yaxlitlashi ishlaydi, faqat u endi qoldiqqa "
            "qo‘llanadi. Quyidagi jadval uchta son uchun to‘liq yo‘lni ko‘rsatadi.")]
    rows = [["x", "tomon s", "qoldiq d", "kod (16-lik)", "tiklanganda"]]
    for x, d, cd in ex:
        rows.append([f"{x:.7f}".rstrip("0").rstrip("."), str(RING.split(x)[0]),
                     g(d, 3), f"0x{cd:08X}", f"{RING.decode(cd):.9f}".rstrip("0").rstrip(".")])
    s += [table(rows, [0.17, 0.12, 0.19, 0.24, 0.28],
                align={1: "CENTER", 3: "CENTER"}),
          P("Jadval 2.1. Uch son uchun to‘liq kodlash yo‘li.", CAP),
          P("Uchinchi qatorga e’tibor bering. x = 0.9999999 uchun qoldiq 10<sup>−7</sup> "
            "atrofida; float32 bu sonni to‘liq aniqlik bilan saqlaydi, chunki u endi "
            "katta sonning kichik qoldig‘i emas, balki mustaqil son. Eski formatda esa "
            "xuddi shu son birlikka yaxlitlanib ketardi — 6-bobdagi o‘lchov shuni "
            "ko‘rsatadi."),
          P("Formatning xossalari", H2)]
    s += bullets([
        "Pastki yarimda (x ≤ 0.5) BZT-R32 <b>aynan</b> float32 bilan bir xil ishlaydi: "
        "s = 0, d = x. Ya’ni yangi format eski formatning buzilishi emas, kengaytmasi.",
        "Yuqori yarimda (x &gt; 0.5) u qoldiqni saqlaydi va nisbiy xatoni qoldiqqa "
        "nisbatan 2<sup>−24</sup> dan oshirmaydi.",
        "Kodlar soni 2<sup>31</sup> ta: belgi biti endi ma’noli, shuning uchun "
        "format hech qanday holatni yo‘qotmaydi.",
        "0 va 1 chegaraviy qiymatlari alohida kelishuvni talab qiladi: [0, 1) yopiq "
        "bo‘lmagan oraliq, 1.0 esa yadro tomonidan ifodalanadi.",
    ])
    s += [P("Oxirgi bandni ochiq aytaman, chunki u formatning yagona nozik joyi. "
            "x = 1.0 bo‘lsa, f = 0 va d = 1 bo‘ladi — bu ta’rifdagi 0.5 chegarasidan "
            "tashqarida. Shuning uchun men 1.0 ni alohida holat sifatida qarayman: "
            "yadro n = 1, qoldiq d = 0. Amalda bu bitta shart operatori, lekin uni "
            "yozib qo‘ymaslik keyinchalik jimgina xatoga olib keladi."),
          P("Xulosa", H2),
          P("Shu bobda qurilgan narsani bir jumlada aytaman: BZT-R32 — bu float32, "
            "faqat unda belgi biti «qaysi tomonda» degan savolga javob beradi, "
            "qolgan yigirma uch bit esa sonning o‘ziga emas, chegaragacha masofaga "
            "sarflanadi. Pastki yarimda ikkala format bir xil ishlaydi, yuqori yarimda "
            "esa yangi format ustunlikka ega. Bu ustunlikning kattaligi 6-bobda "
            "o‘lchanadi, sababi esa 3-bobda isbotlanadi."),
          PageBreak()]

    # ---------------- 3
    T = R["threshold"]
    bands = T["bands"]
    s += chapter("BOB 3 · CHEGARA", "Chegara qayerda bo‘lishi kerak?",
                 "Uch nashr davomida men noto‘g‘ri savol berib yurganman. Bu bobda "
                 "savolni to‘g‘rilayman va javobni isbotlayman.")
    s += [P("Avvalgi nashrlarda halqa bir tomondan ochilardi: son birlikka "
            "yaqinlashganda aniqlik oshardi, noldan uzoqlashganda esa yo‘q. "
            "Tabiiy savol tug‘iladi: halqa qaysi nuqtadan boshlansin? "
            "0.9 danmi, 0.99 danmi, 0.999 danmi? Ikkinchi nashrda men bu savolga "
            "o‘lchov bilan javob berishga urindim va «0.9 yaxshiroq» degan xulosaga "
            "keldim. Bu xulosa noto‘g‘ri edi, lekin sababi qiziqarli."),
          P("Ikki rejim", H2),
          P("Bir tomonlama yozuvda ikkita rejim bor. <b>Tana rejimi</b>: f ning o‘zi "
            "o‘zgarmas qadam bilan saqlanadi, ya’ni mutlaq xato ε<sub>a</sub> ga teng. "
            "<b>Halqa rejimi</b>: d nisbiy aniqlik bilan saqlanadi, ya’ni nisbiy xato "
            "ε<sub>r</sub> ga teng. d ga nisbatan olingan xato shunday ko‘rinadi:"),
          P("tana: &nbsp; ε<sub>a</sub> / d &nbsp;&nbsp;&nbsp;&nbsp; halqa: &nbsp; ε<sub>r</sub>.",
            ParagraphStyle("eq4", parent=BODY, fontName="SerifI", alignment=TA_CENTER,
                           fontSize=10.6, spaceBefore=0, spaceAfter=9)),
          P("Birinchi ifoda d kichraygan sari cheksiz o‘sadi, ikkinchisi o‘zgarmaydi. "
            "Demak halqa rejimini imkon qadar kengroq qo‘llash kerak — chegara "
            "pastga, nolga qarab surilishi lozim. Ikkinchi nashrda men buni "
            "teskari talqin qilganman va chegarani yuqoriga surish xatoni "
            "kamaytiradi deb o‘ylaganman. Jadval shu xatoni ko‘rsatadi.")]
    rows = [["d oralig‘i", "chegara 0.9", "chegara 0.99", "chegara 0.999", "ikki tomonlama"]]
    for i, b in enumerate(bands):
        rows.append([b, g(T["0.9"][i], 2), g(T["0.99"][i], 2), g(T["0.999"][i], 2),
                     g(T["two_sided"][i], 2)])
    s += [table(rows, [0.24, 0.19, 0.19, 0.19, 0.19],
                align={1: "CENTER", 2: "CENTER", 3: "CENTER", 4: "CENTER"},
                highlight=[len(rows) - 1]),
          P("Jadval 3.1. Eng katta nisbiy xato (qoldiqqa nisbatan). O‘lchov: 6 xonali "
            "o‘nlik model, har oraliqda 2 000 nuqta.", CAP),
          P("Jadvalning birinchi to‘rt ustuni deyarli bir xil. Sababi oddiy: eng kichik "
            "oraliqda (10<sup>−6</sup> … 10<sup>−3</sup>) qoldiq har uch holatda ham "
            "halqa rejimiga tushmaydi, chunki chegara qayerda bo‘lishidan qat’i nazar "
            "u tanadan pastda qoladi. Ya’ni bir tomonlama yozuvda chegara tanlovi "
            "muammoni hal qilmaydi — u faqat qaysi oraliqda og‘riq bo‘lishini "
            "o‘zgartiradi. Faqat oxirgi ustun, ikki tomonlama yozuv, barcha "
            "oraliqlarda bir xil kichik xatoni beradi."),
          figure(fig_threshold(),
                 "3-rasm. Bir tomonlama chegaralar (kulrang) va ikki tomonlama yozuv "
                 "(oltin). Faqat oxirgisi barcha oraliqlarda bir xil natija beradi."),
          P("Endi to‘g‘ri savolni qo‘yaman: tana va halqa rejimlari orasidagi "
            "haqiqiy kesishish nuqtasi qayerda? Buni hisoblash qiyin emas. "
            "float32 uchun [0.5, 1) oraliqda ulp = 2<sup>−24</sup>, demak yarim ulp "
            "2<sup>−25</sup>. Halqali yozuvning nisbiy xatosi esa 2<sup>−24</sup>. "
            "Tenglik shartidan:"),
          P("2<sup>−24</sup> = 2<sup>−25</sup> / d &nbsp;&nbsp; ⟹ &nbsp;&nbsp; d = 0.5.",
            ParagraphStyle("eq5", parent=BODY, fontName="SerifI", alignment=TA_CENTER,
                           fontSize=10.8, spaceBefore=0, spaceAfter=10)),
          callout("<b>Teorema 3.1 (optimal chegara).</b> Qoldiqqa nisbatan olingan xato "
                  "bo‘yicha halqali yozuv tana rejimidan faqat va faqat d &lt; 0.5 bo‘lganda "
                  "yaxshiroq. Demak optimal chegara — 0.5, ya’ni sonning eng yaqin chegaraga "
                  "masofasi. 0.9, 0.99 va 0.999 — bu chegaralar emas, o‘zboshimchalik bilan "
                  "tanlangan nuqtalar."),
          P("Isbot. d &lt; 0.5 bo‘lsa, ta’rifga ko‘ra d = 1 − f, ya’ni x birlikka yaqin va "
            "float32 uning qoldig‘ini 2<sup>−25</sup>/d dan kattaroq nisbiy xato bilan "
            "saqlaydi; halqali yozuv esa 2<sup>−24</sup> beradi. Tengsizlikni yechsak "
            "d &lt; 0.5 chiqadi. d &gt; 0.5 bo‘lganda esa x nolga yaqin, float32 ning "
            "nisbiy xatosi 2<sup>−24</sup> — halqa bilan bir xil, ortiqcha foyda yo‘q. "
            "Demak kesishish nuqtasi aynan 0.5. ∎"),
          P("Bu teoremaning amaliy natijasi shu: <b>chegarani tanlash shart emas</b>. "
            "Ikki tomonlama yozuvda d har doim 0.5 dan katta bo‘lmaydi, shuning uchun "
            "butun oraliq «halqa» bo‘lib qoladi va tana rejimi umuman yo‘qoladi. "
            "Aynan shu narsani 2-bobdagi bitta bit bajaradi."),
          P("Nima uchun bu bepul?", H2),
          P("O‘quvchi haqli savol berishi mumkin: ikki tomonlama yozuv qo‘shimcha bit "
            "talab qilmaydimi? Talab qilmaydi, va sababi 5-bobdagi teoremada aniq "
            "yozilgan: [0, 1) oralig‘ida belgi biti hech qachon ishlatilmaydi, ya’ni u "
            "bo‘sh turgan resurs. Men uni yangi ma’no bilan to‘ldirdim, yangi bit "
            "qo‘shmadim. Bu — kitobning eng kichik, lekin eng foydali kuzatuvi."),
          PageBreak()]
    return s


THM_T = ParagraphStyle("tht", fontName="SansSB", fontSize=9.5, leading=13, textColor=NAVY,
                       spaceAfter=3)
THM_S = ParagraphStyle("ths", parent=BODY, fontSize=9.6, leading=14, spaceAfter=4)
THM_P = ParagraphStyle("thp", parent=BODY, fontSize=9.2, leading=13.4, textColor=INK,
                       leftIndent=10, spaceAfter=3)


def theorem(num, title, statement, proof, remark=None, tag="TEOREMA"):
    inner = [P(f'<font name="SansSB" size="7.6" color="#B9862B">{tag} {num}</font>'
               f'<font name="Sans" size="7.6" color="#8A93A8">&nbsp;&nbsp;·&nbsp;&nbsp;</font>'
               f'<font name="SansSB" size="9.5" color="#0A1030">{title}</font>', THM_T),
             P(statement, THM_S)]
    if proof:
        inner.append(P(f'<font name="SansSB" size="8.8">Isbot.</font> {proof}', THM_P))
    if remark:
        inner.append(P(remark, ParagraphStyle("thr", parent=THM_P, textColor=GREY,
                                              fontName="SerifI")))
    t = Table([["", inner]], colWidths=[2.6, CW - 2.6])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), GOLD),
        ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0),
        ("LEFTPADDING", (1, 0), (1, 0), 11), ("RIGHTPADDING", (1, 0), (1, 0), 2),
        ("TOPPADDING", (1, 0), (1, 0), 7), ("BOTTOMPADDING", (1, 0), (1, 0), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return [Spacer(1, 7), t, Spacer(1, 9)]


# ===============================================================  II qism
def part2():
    s = part_page("II", "Isbotlar",
                  "Bu qismda o‘n ikkita teorema bor. Har birining isboti bir necha "
                  "satr: men uzun va chiroyli isbotlardan ko‘ra qisqa va tekshiriladigan "
                  "isbotlarni afzal ko‘raman. Teoremalar shu tartibda joylashgan: avval "
                  "yagonalik va xato chegarasi, keyin bit chegaralari, oxirida tartib va "
                  "geometriya.",
                  ["Yagonalik, xato chegarasi va bepul bit",
                   "Bit chegarasi, halqa birlashmasi va aynan tiklash",
                   "Tartib kaliti va geometriya haqidagi haqiqat"])

    # ---------------- 4
    s += chapter("BOB 4 · ASOSLAR", "Besh isbot",
                 "Birinchi besh teorema formatning mavjudligini, xatosini va narxini "
                 "belgilaydi. Ularsiz keyingi boblar osilib qoladi.")
    s += theorem("I1", "Yagonalik",
                 "Har bir x ∈ [0, 1) uchun Ta’rif 1.1 dagi (s, d) juftlik yagona.",
                 "Ikki holni qaraymiz. Agar x ≤ 0.5 bo‘lsa, s = 0 va d = x yechim beradi; "
                 "s = 1 bo‘lishi uchun d = 1 − x ≥ 0.5 kerak, bu esa d ≤ 0.5 shartini "
                 "faqat x = 0.5 da qanoatlantiradi — u yerda ikkala shoxobcha bir xil "
                 "kodni beradi. Agar x &gt; 0.5 bo‘lsa, s = 0 bo‘lganda d = x &gt; 0.5 "
                 "bo‘lib qoladi, demak s = 1 va d = 1 − x &lt; 0.5 yagona yechim. ∎",
                 "Izoh: x = 0.5 nuqta ikkala shoxobchaning tutashish nuqtasi. Kodlashda "
                 "men s = 0 ni tanlayman; dekodlashda bu hech qanday farq qilmaydi.")
    s += theorem("I2", "Qoldiq xatosining chegarasi",
                 "BZT-R32 da har qanday d ∈ (0, 0.5] uchun |d̂ − d| ≤ 2⁻²⁴ · d.",
                 "binary32 mantissasi p = 24 bit. Eng yaqin songa yaxlitlashda xato yarim "
                 "ulpdan oshmaydi. d ∈ [2ᵉ, 2ᵉ⁺¹) uchun ulp = 2ᵉ⁻²³ ≤ 2⁻²³d, demak yarim "
                 "ulp ≤ 2⁻²⁴d. Bu chegara e ga bog‘liq emas, ya’ni d qanchalik kichik "
                 "bo‘lishidan qat’i nazar o‘rinli. ∎")
    s += theorem("I3", "float32 ning qoldiq qonuni",
                 "x = 1 − d ∈ [0.5, 1) uchun |x̂ − x| ≤ 2⁻²⁵, demak qoldiqqa nisbatan "
                 "xato 2⁻²⁵/d dan oshmaydi va d → 0 da cheksiz o‘sadi.",
                 "[0.5, 1) oraliqda ulp = 2⁻²⁴, yarim ulp 2⁻²⁵. Yaxlitlash xatosi shu "
                 "chegaradan oshmaydi. Uni d ga bo‘lsak, 2⁻²⁵/d hosil bo‘ladi; d kichraygan "
                 "sari bu nisbat o‘sadi. ∎",
                 f"Natija: d = 10⁻⁷ da nazariy chegara {2 ** -25 / 1e-7:.3f}, ya’ni 30%. "
                 f"6-bobdagi o‘lchovda eng katta xato {R['residual'][2]['f32_max']:.3f} — "
                 "chegara ichida.")
    s += theorem("I4", "Optimal chegara",
                 "Qoldiqqa nisbatan olingan xato bo‘yicha halqali yozuv tana rejimidan "
                 "faqat d &lt; 0.5 bo‘lganda yaxshiroq; demak optimal chegara 0.5.",
                 "I2 va I3 dan ikki funksiya chiqadi: ε<sub>ring</sub>(d) = 2⁻²⁴ va "
                 "ε<sub>body</sub>(d) = 2⁻²⁵/d. Tengsizlikni yechamiz: 2⁻²⁴ &lt; 2⁻²⁵/d "
                 "⟺ d &lt; 0.5. d ≥ 0.5 bo‘lganda esa x nolga yaqin, ya’ni tana rejimi "
                 "bilan halqa rejimi bir xil natija beradi. Shuning uchun eng yaxshi "
                 "strategiya — har doim halqani tanlash. ∎")
    s += theorem("I5", "Bepul aniqlik",
                 "BZT-R32 float32 ga nisbatan bitta ham qo‘shimcha bit talab qilmaydi.",
                 "[0, 1) oralig‘ida float32 ning belgi biti doim nol, ya’ni u axborot "
                 "tashimaydi: 31 bit 2³¹ ta kod beradi. BZT-R32 da ham kodlar soni 2³¹ ta, "
                 "faqat ular boshqacha taqsimlangan: yarimi pastki yarimga, yarimi yuqori "
                 "yarimga. Kodlar soni o‘zgarmagani uchun format sig‘imi kamaymaydi, "
                 "aniqlik esa qoldiq bo‘yicha tekislanadi. ∎",
                 "Bu teoremani «bepul tushlik» deb atash mumkin emas: to‘lov 11-teoremada "
                 "ko‘rsatilgan — mutlaq aniqlik hisobiga to‘lanadi.")
    s += [P("Birinchi besh isbot formatning mavjudligini va narxini tugatadi. "
            "Endi men chegaralarga o‘taman: nechta bit yetadi, nimani umuman qilib "
            "bo‘lmaydi va qayerda matematika qat’iy «yo‘q» deydi."),
          P("Xulosa", H2),
          P("Beshta teoremani bir joyga yig‘aman. I1 — yozuv bir ma’noli, ya’ni "
            "hech qanday son ikki xil kodlanmaydi. I2 — qoldiq bo‘yicha xato "
            "2<sup>−24</sup> dan oshmaydi va bu chegara d ga bog‘liq emas. I3 — "
            "float32 ning qoldiq xatosi 2<sup>−25</sup>/d, ya’ni chegaraga yaqinlashgan "
            "sari o‘sadi. I4 — shu ikki funksiyaning kesishishi aynan 0.5, demak "
            "to‘g‘ri yechim ikki tomonlama yozuv. I5 — bu yechim qo‘shimcha bit talab "
            "qilmaydi, chunki belgi biti bo‘sh turgan edi."),
          PageBreak()]

    # ---------------- 5
    s += chapter("BOB 5 · CHEGARALAR", "Yetti isbot",
                 "Bu bobdagi teoremalar asosan «yo‘q» deydi. Menga ular eng qimmatli "
                 "bo‘lib tuyuladi, chunki aynan ular nazariyani ortiqcha va’dalardan "
                 "tozalaydi.")
    bits = R["bits"]
    s += theorem("I6", "Bit chegarasi",
                 "M ta teng ehtimolli qiymatni yo‘qotishsiz saqlash uchun o‘rtacha "
                 "kamida log₂M bit kerak. M = 10⁹ uchun bu 29.90 bit, demak BZT-30 "
                 "deyarli optimal.",
                 "Bu Shennonning kodlash teoremasi (1948) natijasi: entropiya H = log₂M, "
                 "va hech qanday bir ma’noli kod H dan qisqaroq o‘rtacha uzunlik bera "
                 "olmaydi. Hisob: log₂10⁹ = 29.897. BZT-30 ortiqchaligi 30 − 29.897 = "
                 "0.103 bit, ya’ni 0.34%. ∎",
                 "Natija: «27 bitdan 13 bitga» degan birinchi nashr da’vosi matematik "
                 "jihatdan imkonsiz. 13 bit faqat 8 192 xil qiymatni ajratadi.")
    s += theorem("I7", "Halqalarni birlashtirish foydasiz",
                 "Ikki qo‘shni halqani bittaga birlashtirish kamida 2.32 bit yo‘qotadi.",
                 "Halqa kengligi 10 barobar oshsa, bir xil nisbiy aniqlikni saqlash uchun "
                 "mantissaga bitta o‘nlik xona qo‘shiladi: log₂10 = 3.32 bit. Buning "
                 "evaziga daraja maydonida ko‘pi bilan 1 bit tejaladi (ikki holat o‘rniga "
                 "bitta). Sof natija: 3.32 − 1 = 2.32 bit yo‘qotish. ∎",
                 "Shu sababli men halqalarni yiriklashtirish yo‘lidan bormadim: "
                 "matematika ruxsat bermaydi.")
    s += theorem("I8", "Tartib kaliti",
                 "K(x) = raw(d), agar s = 0 bo‘lsa; K(x) = 0x7E000000 − raw(d), agar "
                 "s = 1 bo‘lsa. Bu funksiya [0, 1) da monoton o‘sadi.",
                 "s = 0 bo‘lganda x = d, raw esa d bo‘yicha monoton o‘sadi, demak K ham. "
                 "s = 1 bo‘lganda x = 1 − d, ya’ni d kamayganda x o‘sadi; raw(d) kamayadi, "
                 "demak 0x7E000000 − raw(d) o‘sadi. Tutashish nuqtasida (x = 0.5) ikkala "
                 "shoxobcha 0x3F000000 ni beradi, ya’ni sakrash yo‘q. ∎",
                 f"O‘lchov (8-bob): 1 000 000 namunada qat’iy tartib buzilishi "
                 f"{R['order']['strict64']} ta. 32-bitli kalitda esa "
                 f"{R['order']['ties32']} ta tenglik uchraydi — ular 2⁻²⁴ aniqlikdan "
                 "yaqinroq sonlar.")
    s += theorem("I9", "Kalitning aniqlik chegarasi",
                 "(s, d) juftligidan qurilgan 64-bitli kalit qoldiqni 2⁻⁶⁴ gacha "
                 "ajratadi; binary64 da esa x ning o‘zi 2⁻⁵³ qadam bilan yotadi.",
                 "[0.5, 1) da binary64 ning qadami 2⁻⁵³, demak barcha d &lt; 2⁻⁵⁴ bir xil "
                 "x ga yaxlitlanadi. Kalit esa d ni butun songa aylantiradi: "
                 "q = ⌊d · 2⁶⁴⌋, va 2⁻⁶⁴ dan katta farq qiladigan qoldiqlar har xil q "
                 "beradi. ∎",
                 f"O‘lchov: bir-biridan 2⁻⁶⁴ farq qiladigan 16 ta qoldiq binary64 da "
                 f"{R['order']['collapse']['float64_distinct']} ta qiymat beradi, "
                 f"kalitda esa {R['order']['collapse']['ring_keys_distinct']} ta.")
    s += theorem("I10", "Geometriya entropiyani o‘zgartirmaydi",
                 "30 bitni 5×6 katakka chizish hech qanday siqish bermaydi.",
                 "Biyektiv chizish — bu bit o‘rinlarini almashtirish, ya’ni permutatsiya. "
                 "Permutatsiya axborot miqdorini o‘zgartirmaydi: 2³⁰ kirish holati "
                 "2³⁰ chiqish holatini beradi. Agar chizish biyektiv bo‘lmasa, u "
                 "ma’lumotni yo‘qotadi. ∎",
                 "Demak to‘rning qiymati — didaktik va mnemotexnik, hisoblash emas. "
                 "Buni birinchi nashrda men ortiqcha baholaganman.")
    s += theorem("I11", "Aynan tiklash",
                 "Agar x ∈ [0.5, 1) binary64 son bo‘lsa va d = 1 − x &lt; 2⁻²⁹ bo‘lsa, "
                 "BZT-R32 x ni xatosiz tiklaydi.",
                 "Sterbenz lemmasi bo‘yicha x ∈ [0.5, 2] uchun 1 − x ayirmasi xatosiz "
                 "hisoblanadi, demak d aynan 2⁻⁵³ ga karrali: d = m·2⁻⁵³. d &lt; 2⁻²⁹ "
                 "bo‘lsa, m &lt; 2²⁴, ya’ni d ko‘pi bilan 24 bitli mantissa talab qiladi "
                 "va binary32 da aynan ifodalanadi. Yaxlitlash hech narsani o‘zgartirmaydi. ∎",
                 "O‘lchov (6-bob): 10⁻⁹ … 10⁻⁸ oralig‘ida qayta tiklash 100% aynan. "
                 "Aynan shu sababli jadvalda o‘sha ustunda mediana nolga teng.")
    s += theorem("I12", "Savdo teoremasi",
                 "32 bit bilan bir vaqtda ham mutlaq, ham nisbiy aniqlikni teng "
                 "qilib bo‘lmaydi: fixed32 va BZT-R32 turli metrikalarda yutadi, "
                 "kesishish nuqtasi d = 2⁻⁹.",
                 "fixed32 [0, 1] da absolut yarim xato 2⁻³³, demak nisbiy xato 2⁻³³/d. "
                 "BZT-R32 nisbiy xatosi 2⁻²⁴. Tenglik: 2⁻³³/d = 2⁻²⁴ ⟹ d = 2⁻⁹ ≈ 0.00195. "
                 "Demak d &gt; 0.002 bo‘lganda fixed32 qoldiqqa nisbatan yaxshiroq, "
                 "d &lt; 0.002 bo‘lganda BZT-R32 yaxshiroq. Ikkalasini bir vaqtda "
                 "qondirish uchun 2³² kod yetmaydi. ∎",
                 f"O‘lchov (7-bob): «1 ga yaqin» to‘plamda BZT-R32 fixed32 dan "
                 f"{R['shootout']['near1']['fixed32'][0] / R['shootout']['near1']['BZT-R32'][0]:.0f} "
                 "barobar aniqroq, «tekis» to‘plamda esa fixed32 "
                 f"{R['shootout']['uniform']['BZT-R32'][0] / R['shootout']['uniform']['fixed32'][0]:.0f} "
                 "barobar aniqroq.")
    s += [P("Shu bilan isbotlar tugadi. E’tibor bergan bo‘lsangiz, ularning hech biri "
            "yangi matematikani talab qilmadi: hammasi yaxlitlash qoidalari, Sterbenz "
            "lemmasi va sanash bilan hal bo‘ldi. Men buni kamchilik deb hisoblamayman — "
            "aksincha, tekshiriladigan natija aynan shunday bo‘ladi."), PageBreak()]
    return s




# ==============================================================  III qism
def part3():
    s = part_page("III", "O‘lchovlar",
                  "Bu qismda fikr yo‘q, faqat raqamlar bor. Har bir jadval bitta skript "
                  "tomonidan hisoblangan va xom natija bilan birga berilgan. "
                  "O‘quvchi istalgan qatorni o‘zi qayta hisoblab ko‘rishi mumkin.",
                  ["Qoldiq xatosi: 1/d qonuni va uning chegarasi",
                   "Besh format musobaqasi va qaror matritsasi",
                   "Tartib, siqish, tezlik va umumlashtirilgan format"])

    # ---------------- 6
    res = R["residual"]
    rt = R["ring_roundtrip"]
    s += chapter("BOB 6 · XATO", "Qoldiq qanchalik aniq saqlanadi",
                 "Bu bobdagi jadval kitobning eng muhim o‘lchovi. Unda nazariy chegara "
                 "va haqiqiy natija yonma-yon turadi.")
    rows = [["d oralig‘i", "float32 mediana", "float32 maks.", "BZT-R32 mediana",
             "BZT-R32 maks.", "yutuq"]]
    for r in res:
        rows.append([r["decade"].replace("..", " … "), g(r["f32_median"], 2),
                     g(r["f32_max"], 2), g(r["ring_median"], 2), g(r["ring_max"], 2),
                     ("∞" if r["gain"] is None else f"{r['gain']:.0f}×")])
    s += [table(rows, [0.22, 0.16, 0.16, 0.16, 0.15, 0.15],
                align={1: "CENTER", 2: "CENTER", 3: "CENTER", 4: "CENTER", 5: "CENTER"}),
          P("Jadval 6.1. Har bir o‘nlikda 20 000 nuqta; xato qoldiqqa nisbatan olingan. "
            "«Yutuq» — medianalarning nisbati.", CAP),
          figure(fig_residual(),
                 "6-rasm. Nuqtalar o‘lchangan medianalar, chiziqlar nazariy chegaralar. "
                 "float32 chizig‘i 1/d qonuni bo‘yicha ko‘tariladi, BZT-R32 chizig‘i gorizontal."),
          P("Jadvalda uch narsa ko‘zga tashlanadi. Birinchisi: float32 ning mediana xatosi "
            "har o‘nlikda o‘n barobar o‘sadi — bu aynan 1/d qonuni. Ikkinchisi: BZT-R32 "
            "ning xatosi hamma joyda bir xil, 2·10<sup>−8</sup> atrofida, va maksimal "
            "qiymat 5.96·10<sup>−8</sup> = 2<sup>−24</sup> dan oshmaydi — I2 teoremasi "
            "buni aynan bashorat qilgan. Uchinchisi: eng kichik o‘nlikda float32 butunlay "
            "ishlamaydi. d = 10<sup>−9</sup> bo‘lganda son birlikka shunchalik yaqinki, "
            "float32 uni umuman ajratmaydi va 100% xato beradi."),
          callout(f"<b>Asosiy natija.</b> 10<sup>−7</sup> atrofidagi qoldiqlarda BZT-R32 "
                  f"float32 dan {res[2]['gain']:.0f} barobar, 10<sup>−9</sup> atrofida esa "
                  "butunlay aniqroq ishlaydi: float32 100% xato beradi, BZT-R32 esa "
                  "xatosiz tiklaydi (I11 teoremasi)."),
          P("Nima uchun birinchi o‘nlikda mediana nolga teng?", H2),
          P("Bu o‘lchovdagi eng nozik joy va men uni yashirmayman. Tajribada sonlar "
            "x = 1 − d ko‘rinishida, ya’ni binary64 da qurilgan. Sterbenz lemmasi bo‘yicha "
            "bunday sonning qoldig‘i aynan 2<sup>−53</sup> ga karrali bo‘ladi. Agar "
            "d &lt; 2<sup>−29</sup> bo‘lsa, bu qoldiq 24 bitga sig‘adi va BZT-R32 uni "
            "xatosiz saqlaydi — I11 teoremasi shuni aytadi. Demak nol — bu xato emas, "
            "nazariyaning bevosita natijasi."),
          P("Lekin shu yerda o‘quvchi haqli e’tiroz bildirishi mumkin: agar sonlar shu "
            "tarzda qurilgan bo‘lsa, o‘lchov sun’iy. To‘g‘ri. Shuning uchun men ikkinchi "
            "o‘lchovni ham qo‘shdim: 200 000 tasodifiy son, ulardan uchdan biri birlikka "
            "yaqin, va natija quyidagicha."),
          table([["Ko‘rsatkich", "Qiymat"],
                 ["Namunalar soni", n(rt["n"])],
                 ["Turli kodlar", n(rt["distinct_codes"])],
                 ["Eng katta mutlaq xato", g(rt["max_abs"], 2)],
                 ["Eng katta nisbiy xato (qoldiqqa)", g(rt["max_rel_dist"], 2)],
                 ["Median nisbiy xato", g(rt["median_rel_dist"], 2)],
                 ["Aynan tiklangan namunalar", pct(rt["exact_share"])]],
                [0.55, 0.45]),
          P("Jadval 6.2. Tasodifiy aralash to‘plam ustidagi qayta tiklash.", CAP),
          P("Eng katta xato 5.96·10<sup>−8</sup> — bu aynan 2<sup>−24</sup>. Ya’ni "
            "nazariy chegara o‘lchovda bir marta ham buzilmagan. Aynan tiklangan "
            "namunalar ulushi kichik (2.4%), chunki tasodifiy binary64 sonlar odatda "
            "53 bitli mantissa talab qiladi; ularning faqat bir qismi 24 bitga sig‘adi."),
          PageBreak()]

    # ---------------- 7
    sh = R["shootout"]
    s += chapter("BOB 7 · MUSOBAQA", "Besh format, uch to‘plam",
                 "Endi BZT-R32 ni boshqa 32 va 16 bitli formatlar bilan bir xil "
                 "maydonda qo‘yib ko‘raman. Bu yerda men o‘zimni himoya qilmayman: "
                 "qayerda yutqazsam, shuni yozaman.")
    rows = [["Format", "1 ga yaqin: mediana", "1 ga yaqin: maks.", "Tekis: mediana",
             "0 ga yaqin: mediana", "Maks. mutlaq"]]
    labels = [("float32", "float32"), ("bfloat16", "bfloat16 (8 bit mantissa)"),
              ("float16", "float16 (10 bit mantissa)"), ("fixed32", "fixed32 ([0,1], 32 bit)"),
              ("BZT-R32", "BZT-R32")]
    for key, lab in labels:
        r1 = sh["near1"][key]
        ru = sh["uniform"][key]
        r0 = sh["near0"][key]
        rows.append([lab, g(r1[0], 2), g(r1[1], 2), g(ru[0], 2), g(r0[0], 2), g(r1[2], 2)])
    s += [table(rows, [0.27, 0.155, 0.145, 0.14, 0.15, 0.14],
                align={1: "CENTER", 2: "CENTER", 3: "CENTER", 4: "CENTER", 5: "CENTER"},
                highlight=[5]),
          P("Jadval 7.1. Nisbiy xato qoldiqqa nisbatan olingan; har to‘plamda 20 000 son. "
            "Oxirgi ustun — «1 ga yaqin» to‘plamdagi eng katta mutlaq xato.", CAP),
          P("Jadvalni uch qismga bo‘lib o‘qiyman."),
          P("Birinchidan, <b>pastki yarimda BZT-R32 float32 bilan aynan bir xil</b>. "
            "«0 ga yaqin» ustunida ikkala formatning raqamlari bitma-bit mos keladi — "
            "bu tasodif emas, konstruksiyaning natijasi: u yerda s = 0 va d = x. "
            "Demak yangi format hech narsani buzmaydi, u faqat yuqori yarimni "
            "qo‘shadi."),
          P("Ikkinchidan, <b>yuqori yarimda farq uch-to‘rt tartibga yetadi</b>. float32 "
            "uchun mediana 1.1·10<sup>−4</sup>, BZT-R32 uchun 2.1·10<sup>−8</sup>; "
            "eng katta xatoda esa 0.20 va 5.9·10<sup>−8</sup> — ya’ni 3.4 million "
            "barobar. Bu raqam men yozgan eng katta raqam emas, lekin eng ishonchli "
            "raqam, chunki u bitta jadvalda, bitta dastur bilan olingan."),
          P("Uchinchidan, <b>fixed32 jiddiy raqib</b>. U «1 ga yaqin» to‘plamda ham, "
            "«tekis» to‘plamda ham yomon emas, ba’zi joyda BZT-R32 dan aniqroq. "
            "Buning sababi I12 teoremasida: fixed32 ning mutlaq xatosi tekis, va agar "
            "qoldiqlar 0.002 dan katta bo‘lsa, u qoldiqqa nisbatan ham yutadi. "
            "Shu sababli men «BZT-R32 eng yaxshi format» demayman. Men aniqroq gapiraman: "
            "<b>qoldiqlar kichik bo‘lsa, BZT-R32 yaxshi; qoldiqlar katta bo‘lsa, fixed32 "
            "yaxshi.</b>"),
          P("Qaror matritsasi", H2),
          table([["Vaziyat", "Tanlov", "Sabab"],
                 ["d &lt; 0.002, yuqori aniqlik kerak", "BZT-R32", "2⁻²⁴ tekis nisbiy xato"],
                 ["d &gt; 0.002, oraliq ma’lum", "fixed32", "2⁻³³ tekis mutlaq xato"],
                 ["Diapazon noma’lum, d kichik", "BZT-R32", "daraja maydoni saqlanadi"],
                 ["16 bit yetadi, d &gt; 10⁻³", "bfloat16 emas, float16", "bfloat16 1% beradi"],
                 ["Manfiy sonlar ham bor", "33 bit yoki 1 bit kamaytirish", "belgi biti band"]],
                [0.40, 0.26, 0.34]),
          P("Jadval 7.2. Qaysi holatda qaysi format. Bu — nazariyaning amaliy xulosasi.", CAP),
          P("Oxirgi qatorga alohida to‘xtayman, chunki u formatning chegarasini "
            "ko‘rsatadi. Agar dasturda manfiy sonlar ham uchrasa, belgi bitini "
            "«tomon» ga berib bo‘lmaydi: yo 33 bit kerak, yo mantissadan bir bit "
            "berish kerak (aniqlik ikki barobar kamayadi). Demak BZT-R32 — bu "
            "[0, 1) yoki [0, 1] oraliqlariga ixtisoslashgan format, universal format "
            "emas. Men buni birinchi kundan aytib qo‘yishim kerak edi."),
          PageBreak()]

    # ---------------- 8
    od = R["order"]
    s += chapter("BOB 8 · TARTIB", "Kalit, tenglik va nozik tartib",
                 "Tartiblash — formatning eng amaliy qo‘llanishi. Ma’lumotlar bazasi, "
                 "qidiruv, statistik hisobot — hammasi sonlarni tartiblaydi. Bu bobda "
                 "kalitning qanchalik ishonchli ekanini o‘lchayman.")
    s += [P("I8 teoremasi kalitning monoton ekanini isbotladi. Lekin isbot bilan amaliyot "
            "orasida har doim bir savol qoladi: yaxlitlash tenglik yaratadimi? "
            "Javob: ha, va buni yashirmaslik kerak. 32-bitli kalit 2<sup>−24</sup> "
            "aniqlikda ishlaydi, shuning uchun undan yaqinroq sonlar bir xil kalit "
            "olishi mumkin. 64-bitli kalit esa bu muammoni deyarli yo‘q qiladi."),
          table([["Kalit", "Qat’iy buzilish", "Tenglik", "Xulosa"],
                 ["32-bitli (kod ichidan)", n(od["strict32"]), n(od["ties32"]),
                  "tartib saqlanadi, tenglik 0.3%"],
                 ["64-bitli (qoldiqdan)", n(od["strict64"]), n(od["ties64"]),
                  "amalda to‘liq tartib"],
                 ["Faqat halqa raqami", n(od["violations_ring_index"]),
                  n(od["ties_ring_index"]), "kalit sifatida yaroqsiz"]],
                [0.27, 0.19, 0.19, 0.35],
                align={1: "CENTER", 2: "CENTER"}),
          P("Jadval 8.1. 1 000 000 namunada tartib tekshiruvi.", CAP),
          P("Uchinchi qator — avvalgi nashrlardagi xatoning izi. Birinchi nashrda men "
            "«halqa raqami bo‘yicha tartiblash» ni taklif qilganman. O‘lchov shuni "
            "ko‘rsatadiki, million juftlikning deyarli barchasida halqa raqami teng "
            "(999 986 ta), ya’ni u tartibni umuman aniqlamaydi. Halqa raqami — bu "
            "qo‘pol guruhlash, kalit emas. Buni tan olish uchun uch nashr kerak bo‘ldi."),
          figure(fig_key(),
                 "8-rasm. Chapda: kalit x bo‘yicha monoton o‘sadi, 0.5 da shoxobchalar "
                 "tutashadi. O‘ngda: binary64 ajratmaydigan 16 ta qoldiqni kalit ajratadi."),
          P("O‘ng paneldagi rasm men uchun kutilmagan natija bo‘ldi. Men dastlab kalitni "
            "faqat tartiblash uchun qulaylik deb o‘ylagandim. Keyin payqadimki, u "
            "binary64 dan <i>ko‘proq</i> narsani ajratadi: agar d manbadan to‘g‘ridan-to‘g‘ri "
            "olinsa (masalan, 1 − v/c ni hisoblashda), kalit d ni 2<sup>−64</sup> gacha "
            "ajratadi, binary64 esa x ni 2<sup>−53</sup> qadam bilan saqlaydi. Ya’ni "
            "qoldiq orqali yozuv nafaqat aniqlikni tekislaydi, balki ba’zi hollarda "
            "aniqlikni <i>oshiradi</i>."),
          callout("<b>Amaliy natija.</b> Ma’lumotlar bazasida qoldiqlarni saqlash kerak "
                  "bo‘lsa, ularni (tomon, qoldiq) juftligi sifatida saqlash va kalitni "
                  "shu juftlikdan qurish kerak. Bu indeksni buzmaydi, tartibni esa "
                  "aniqroq qiladi."),
          PageBreak()]

    # ---------------- 9
    cp = R["compression"]
    s += chapter("BOB 9 · SIQISH", "Hajm: nima kamayadi va nima kamaymaydi",
                 "Bu bob avvalgi nashrlardagi eng katta va’dani tekshiradi. "
                 "Birinchi nashrda «1 TB → 83 GB» deb yozilgan edi. O‘lchov javob beradi.")
    rows = [["Ma’lumot", "4 bit", "4 bit + zlib", "SNR, dB", "1 TB → GB", "zlib (yo‘qotishsiz)"]]
    for k, v in cp.items():
        if not isinstance(v, list):
            continue
        rows.append([k, f"{v[0]:.1f}×", f"{v[1]:.1f}×", f"{v[2]:.0f}", f"{1000 / v[1]:.0f}",
                     f"{v[3]:.2f}×"])
    s += [table(rows, [0.24, 0.12, 0.16, 0.12, 0.15, 0.21],
                align={1: "CENTER", 2: "CENTER", 3: "CENTER", 4: "CENTER", 5: "CENTER"}),
          P("Jadval 9.1. 1 000 000 float32 son, 250 talik bloklar, 4 bitli kvantlash. "
            "Har blok uchun minimum va qadam alohida saqlanadi (32 bayt / 1 000 son).", CAP),
          figure(fig_comp(),
                 "9-rasm. Siqish nisbati. 4 bitli kvantlash hamma joyda bir xil 7.5× beradi; "
                 "qo‘shimcha yutuq faqat ma’lumot tuzilmasidan keladi."),
          P("Jadval uch narsani ko‘rsatadi va uchtasi ham men uchun noqulay."),
          P("Birinchidan, <b>4 bitli kvantlash hamma joyda bir xil 7.5× beradi</b>, chunki "
            "u shunchaki har sonni yarim baytga joylaydi. Bu yutuq BZT ga tegishli emas — "
            "uni har qanday kvantlash beradi. Farq faqat sifatda: sinus uchun 74 dB, "
            "tasodifiy ma’lumot uchun 30 dB."),
          P("Ikkinchidan, <b>zlib qo‘shimchasi ma’lumotga juda bog‘liq</b>: silliq "
            "ma’lumotda 100×, tasodifiyda esa 7.5× (ya’ni hech narsa). Bu kutilgan "
            "natija: siqish faqat takrorlanishdan kelib chiqadi, takrorlanish bo‘lmasa "
            "u ham yo‘q."),
          P(f"Uchinchidan, <b>tasodifiy baytlar siqilmaydi</b>: o‘lchangan nisbat "
            f"{cp['random_zlib']:.4f}. Bu I6 teoremasining amaliy tasdig‘i. Shuning uchun "
            "«1 TB → 83 GB» da’vosi faqat ma’lum bir ma’lumot turi uchun, kvantlash "
            "hisobiga to‘g‘ri bo‘lishi mumkin; universal qonun sifatida esa noto‘g‘ri."),
          callout("<b>Xulosa.</b> BZT halqali yozuv fayl hajmini kamaytirmaydi. U "
                  "aniqlikni qayta taqsimlaydi. Hajm kamayishi kerak bo‘lsa, kvantlash, "
                  "delta kodlash yoki zlib kabi vositalar kerak — va ularning chegarasi "
                  "ham axborot entropiyasi bilan belgilanadi."),
          PageBreak()]

    # ---------------- 10
    pk = R["pack"]
    p4, p1 = pk["4"], pk["1"]
    v4rate = None
    for line in pk.get("v4", []):
        if line.startswith("BZT30 encode Mvalues/s="):
            v4rate = float(line.split("=")[1]) / 1000.0
    s += chapter("BOB 10 · TEZLIK", "O‘n sakkiz barobar",
                 "To‘rtinchi nashrning packer’i sekin edi va men buni tan olganman. "
                 "Bu bobda uni qanday tezlashtirganimni va natijani ko‘rsataman.")
    s += [P("30-bitli packing uchun eng sodda yo‘l — har sonni besh baytga bitma-bit "
            "ko‘chirish. To‘rtinchi nashrda aynan shunday qilingan va natija "
            f"{p4['gval_pack_naive']:.2f} Gqiymat/s bo‘lgan. Bu sekin, chunki har son "
            "uchun beshta bayt ustida alohida amal bajariladi."),
          P("Men ikki yo‘lni sinab ko‘rdim. Birinchisi — 128-bitli akkumulyator: to‘rtta "
            "son 120 bitga sig‘adi, ya’ni 15 bayt, va ularni bitta 128-bitli siljish "
            "bilan yig‘ish mumkin. Ikkinchisi — 32-bitli bufer: 30 va 32 sonlari 2 ga "
            "bo‘linadi, shuning uchun 16 ta son aynan 15 ta 32-bitli so‘zga sig‘adi. "
            "Ikkinchi yo‘l tezroq chiqdi, chunki 64-bitli siljish 128-bitli siljishdan "
            "arzon."),
          table([["Amal", "1 oqim", "4 oqim", "izoh"],
                 ["nusxa (memcpy)", f"{p1['gval_copy']:.2f}", f"{p4['gval_copy']:.2f}",
                  "solishtirish uchun chegara"],
                 ["sodda packing (v4.0)", f"{p1['gval_pack_naive']:.2f}",
                  f"{p4['gval_pack_naive']:.2f}", "baytma-bayt"],
                 ["128-bitli akkumulyator", f"{p1['gval_pack_u128']:.2f}",
                  f"{p4['gval_pack_u128']:.2f}", "4 son → 15 bayt"],
                 ["32-bitli bufer", f"{p1['gval_pack_buf']:.2f}",
                  f"{p4['gval_pack_buf']:.2f}", "16 son → 15 so‘z"],
                 ["unpacking: sodda", "—", f"{p4['gval_unpack_naive']:.2f}", "baytma-bayt"],
                 ["unpacking: 32-bitli bufer", "—", f"{p4['gval_unpack_buf']:.2f}",
                  "tanlangan yo‘l"]],
                [0.36, 0.15, 0.15, 0.34],
                align={1: "CENTER", 2: "CENTER"}, highlight=[4]),
          P("Jadval 10.1. Gqiymat/s; 50 million son, besh takror, mediana.", CAP),
          figure(fig_pack(),
                 "10-rasm. Chapda packing, o‘ngda unpacking. Kulrang — bir oqim, ko‘k — "
                 "to‘rt oqim."),
          P(f"Yangi packer sodda variantdan <b>{p4['speedup_pack_buf']:.0f} barobar</b> "
            f"tez va nusxadan atigi {p4['ms_pack_buf'] / p4['ms_copy']:.2f} barobar sekin. "
            "Ya’ni 30-bitli saqlash endi xotirani ko‘chirish tezligida ishlaydi: "
            "to‘liq fayl uchun 200 MB o‘qish va 187.5 MB yozish kerak, bu esa xotira "
            "polosasining tabiiy chegarasi."),
          P("Ikki muhim kuzatuv. Birinchisi: to‘rt oqim deyarli hech narsa qo‘shmaydi "
            f"({p1['gval_pack_buf']:.2f} → {p4['gval_pack_buf']:.2f}), chunki masala "
            "hisoblashda emas, xotirada. Ikkinchisi: v4.0 kodi to‘rt oqimda ham "
            f"{v4rate:.2f} Gqiymat/s dan oshmagan, ya’ni parallelizm sekin algoritmni "
            "qutqarmaydi."),
          P("Tasodifiy murojaat", H2),
          P("Siqilgan massivda bitta elementni o‘qish uchun 30-bitli chegarani kesib "
            "o‘tish kerak: bayt manzili va siljish hisoblanadi, so‘ngra 8 bayt "
            "o‘qiladi. Bu qo‘shimcha ish. Men 1 000 000 tasodifiy murojaatni o‘lchadim."),
          table([["Rejim", "Bir murojaat, ns", "Nisbat"],
                 ["tekislangan uint32", f"{p4['ra_ns_aligned']:.2f}", "1.00"],
                 ["30-bitli packing", f"{p4['ra_ns_packed']:.2f}",
                  f"{p4['ra_slowdown']:.2f}"]],
                [0.44, 0.30, 0.26], align={1: "CENTER", 2: "CENTER"}),
          P("Jadval 10.2. Tasodifiy murojaat kechikishi (bitta oqim, 1 000 000 murojaat).", CAP),
          P(f"Ya’ni siqilgan massivda tasodifiy murojaat {p4['ra_slowdown']:.2f} barobar "
            "sekin. Bu kutilgan narx: 6.25% joy tejash uchun 37–48% kechikish to‘lanadi. "
            "Ketma-ket o‘qishda esa narx deyarli yo‘q. Demak 30-bitli format ketma-ket "
            "skanerlash uchun mos, tasodifiy murojaat ko‘p bo‘lgan indekslar uchun esa "
            "tekislangan 32 bit afzal."),
          PageBreak()]

    # ---------------- 11
    fr = R["frame"]
    s += chapter("BOB 11 · UMUMLASHTIRISH", "BZT-F: ixtiyoriy oraliq",
                 "BZT-30 ning kuchi uning torligida: 10⁹ lik oraliq ma’lum bo‘lsa, "
                 "30 bit yetadi. Ammo amalda oraliq oldindan noma’lum. Bu bobda men "
                 "formatni umumlashtiraman va uning chegarasini o‘lchayman.")
    s += [P("G‘oya sodda: bazani fayl sarlavhasiga yozamiz, kenglikni esa ma’lumotdan "
            "hisoblaymiz. Agar qiymatlar [a, b] da yotsa, har biri uchun "
            "w = ⌈log₂(b − a + 1)⌉ bit yetadi. Bu usul adabiyotda <i>frame of reference</i> "
            "yoki <i>FOR</i> deb ataladi va men uni yangi deb e’lon qilmayman. "
            "Mening hissam — uni BZT bilan birlashtirish va blokli variantning qachon "
            "foyda berishini o‘lchash."),
          table([["Ma’lumot", "uint32", "BZT-F bitta baza", "BZT-F 1024 blok", "zlib"],
                 ["tekis 10⁹", "4.00 MB", f"{fr['uniform 1e9']['bytes_global'] / 1e6:.2f} MB",
                  f"{fr['uniform 1e9']['bytes_block'] / 1e6:.2f} MB",
                  f"{fr['uniform 1e9']['bytes_zlib32'] / 1e6:.2f} MB"],
                 ["ketma-ket", "4.00 MB", f"{fr['ketma-ket']['bytes_global'] / 1e6:.2f} MB",
                  f"{fr['ketma-ket']['bytes_block'] / 1e6:.2f} MB",
                  f"{fr['ketma-ket']['bytes_zlib32'] / 1e6:.2f} MB"],
                 ["kam kardinallik", "4.00 MB",
                  f"{fr['kam kardinallik']['bytes_global'] / 1e6:.2f} MB",
                  f"{fr['kam kardinallik']['bytes_block'] / 1e6:.2f} MB",
                  f"{fr['kam kardinallik']['bytes_zlib32'] / 1e6:.2f} MB"],
                 ["klasterlangan", "4.00 MB",
                  f"{fr['klasterlangan']['bytes_global'] / 1e6:.2f} MB",
                  f"{fr['klasterlangan']['bytes_block'] / 1e6:.2f} MB",
                  f"{fr['klasterlangan']['bytes_zlib32'] / 1e6:.2f} MB"],
                 ["vaqt belgilari", "4.00 MB",
                  f"{fr['vaqt belgilari']['bytes_global'] / 1e6:.2f} MB",
                  f"{fr['vaqt belgilari']['bytes_block'] / 1e6:.2f} MB",
                  f"{fr['vaqt belgilari']['bytes_zlib32'] / 1e6:.2f} MB"]],
                [0.22, 0.15, 0.23, 0.20, 0.20],
                align={1: "CENTER", 2: "CENTER", 3: "CENTER", 4: "CENTER"}),
          P("Jadval 11.1. 1 000 000 butun son; sarlavha va CRC hisobga olingan. "
            "Barcha qayta tiklashlar aynan (tekshirilgan).", CAP),
          figure(fig_frame(),
                 "11-rasm. To‘liq fayl hajmi. Blokli rejim tuzilmali ma’lumotda yutadi, "
                 "tekis ma’lumotda esa bitta baza optimal."),
          P("Jadvaldan to‘rtta xulosa chiqadi."),
          P("1. <b>Tekis ma’lumotda bitta baza optimal</b>: 3.75 MB, ya’ni 30 bit. "
            "Blokli rejim sarlavha hisobiga 0.2% yutqazadi. Bu I6 teoremasiga mos: "
            "tekis taqsimotda hech qanday usul 29.9 bitdan pastga tusha olmaydi."),
          P("2. <b>Ketma-ket va vaqt belgilarida blokli rejim ikki barobar yutadi</b>: "
            "2.50 → 1.26 MB va 3.38 → 2.13 MB. Sababi oddiy: blok ichida qiymatlar "
            "yaqin, demak kenglik kichik. Bu — FOR ning asosiy kuchi."),
          P("3. <b>Kam kardinallikda FOR zlib dan ham yaxshi</b>: 0.38 MB va 0.57 MB. "
            "Sababi: 7 xil qiymat 3 bit bilan ifodalanadi, zlib esa takrorlanishni "
            "lug‘at orqali kodlaydi va sarlavhaga ko‘proq sarflaydi."),
          P("4. <b>Saralangan vaqt belgilarida zlib yutadi</b>: 1.95 MB va 2.13 MB. "
            "Sababi: saralangan butun sonlar orasidagi farq kichik, va zlib bu "
            "takrorlanishni yaxshi kodlaydi; delta kodlash yanada yaxshi bo‘lardi. "
            "Ya’ni FOR universal yechim emas."),
          callout("<b>Umumiy xulosa.</b> Formatlar urushida g‘olib yo‘q. Har bir usul "
                  "ma’lumot tuzilmasining bir turiga moslashgan: FOR — kichik oraliqqa, "
                  "zlib — takrorlanishga, kvantlash — ortiqcha aniqlikka. BZT ning "
                  "hissasi — qoldiq aniqligini to‘g‘ri taqsimlash, siqish emas."),
          P("Amaliyot uchun uchta maslahat", H2),
          P("1. Formatni tanlashdan oldin ma’lumotning oraliq kengligini o‘lchang. "
            "Agar kenglik 30 bitdan kichik bo‘lsa, BZT-F bitta baza bilan deyarli "
            "optimal bo‘ladi va hech qanday kutubxona kerak emas."),
          P("2. Agar qiymatlar tartiblangan bo‘lsa, blokli rejimni sinab ko‘ring, lekin "
            "delta kodlashni ham unutmang: saralangan vaqt belgilarida zlib bizdan "
            "yutdi."),
          P("3. Sarlavhani hisobga oling. 1 000 sonli kichik bloklarda 24 baytlik "
            "sarlavha foydaning katta qismini yeb qo‘yadi; shuning uchun blok "
            "o‘lchamini kamida 1 024 qilib tanlash kerak."),
          PageBreak()]
    return s


# ===============================================================  IV qism
def part4():
    s = part_page("IV", "Ochiq savollar",
                  "To‘rtinchi nashr oxirida men o‘n bitta savolni yozib qoldirganman. "
                  "Bu qismda ularning har biriga yozma javob beraman: isbot, o‘lchov "
                  "yoki «hali ochiq». Uchinchi javob ham javob, va men uni yashirmayman.",
                  ["Savollar va ularning holati",
                   "Nima isbotlandi, nima o‘lchandi, nima ochiq qoldi"])

    s += chapter("BOB 12 · SAVOLLAR", "O‘n bir savolga javob",
                 "Savollarni men o‘zim yozganman, shuning uchun ular qulay emas. "
                 "Aynan shu yaxshi: qulay savolga javob berish oson.")
    rows = [["Savol", "Javob", "Holat"],
            ["Yadro-halqa yozuvida bit packing va offset kodlashdan boshqa yangi "
             "matematik amal bormi?",
             "Yo‘q. Yangi amal emas, yangi <i>parametrlash</i>: qoldiq bo‘yicha tekis "
             "nisbiy aniqlik. Bu float32 ni qayta parametrlash.", "Isbot (I2, I5)"],
            ["Geometriya hisoblashda foyda beradimi yoki faqat vizualizatsiyami?",
             "Faqat vizualizatsiya. Biyektiv chizish permutatsiya, entropiya o‘zgarmaydi.",
             "Isbot (I10)"],
            ["Qaysi ish yuklamasiga foyda beradi?",
             "Qoldiq kichik bo‘lgan hisoblarga: fizika, ML log-ehtimollik, datchik "
             "signallari, tartiblash kalitlari. Saqlash hajmiga foyda bermaydi.",
             "O‘lchov (6–9)"],
            ["Siqish, dekodlash tezligi va tasodifiy murojaat orasidagi aniq savdo?",
             "30-bitli packing: −6.25% hajm, +37–48% tasodifiy murojaat kechikishi, "
             "ketma-ket o‘qishda narx yo‘q.", "O‘lchov (10)"],
            ["Qat’iy belgilangan oraliqdan tashqariga umumlashtirish bormi?",
             "Ha: BZT-F — bazani sarlavhaga yoki blokka yozish. Kenglik ma’lumotdan "
             "hisoblanadi; bu FOR usuli.", "Isbot + o‘lchov (11)"],
            ["Payload hajmi bilan to‘liq fayl hajmi qanday solishtiriladi?",
             "Payload 6.25% tejaydi; sarlavha va CRC bilan 5.6–6.2% qoladi. Blokli "
             "rejimda sarlavha 0.8%.", "O‘lchov (11)"],
            ["Encode/decode tezligi qanday?",
             f"Encode {R['pack']['4']['gval_pack_buf']:.2f}, decode "
             f"{R['pack']['4']['gval_unpack_buf']:.2f} Gqiymat/s (4 oqim, C++).",
             "O‘lchov (10)"],
            ["Oqimlar soni va arxitektura natijaga qanday ta’sir qiladi?",
             "Deyarli yo‘q: 1 oqimda ham 2.4 Gqiymat/s. Masala xotira polosasida, "
             "hisoblashda emas.", "O‘lchov (10)"],
            ["Tasodifiy murojaat va ketma-ket skanerlash narxi?",
             f"Tasodifiy: {R['pack']['4']['ra_slowdown']:.2f}× sekin. Ketma-ket: "
             "nusxa tezligiga teng.", "O‘lchov (10)"],
            ["Ma’lumot taqsimoti natijani o‘zgartiradimi?",
             "Ha, keskin: tekis ma’lumotda 30 bit optimal, blokli rejim yutqazadi; "
             "klasterlangan ma’lumotda 13 bit yetadi.", "O‘lchov (11)"],
            ["Qoldiqni saqlash yig‘iladigan xatoni kamaytiradimi?",
             "Qisman. 10⁷ qadamli zanjirda xato 11.1% dan 4.9% ga tushadi, lekin "
             "double bilan solishtirganda hali ham katta. Format yig‘indini "
             "tuzatmaydi — buni Kahan yoki double qiladi.", "O‘lchov (12.2)"]]
    s += [table(rows, [0.34, 0.46, 0.20], align={2: "LEFT"})]
    s += [P("Jadval 12.1. O‘n bir savol va ularning holati.", CAP),
          P("Eng muhim javob — birinchi qator. Men uzoq vaqt «yangi matematik amal» "
            "izladim va topa olmadim, chunki u yo‘q. Bor narsa — parametrlash tanlovi: "
            "qaysi kattalikni (x ni yoki d ni) tekis aniqlik bilan saqlash. Bu tanlov "
            "muhim, chunki u qaysi xato turini kichik qilishni belgilaydi. Lekin u "
            "yangi algebra emas va men buni endi yashirmayman."),
          P("Yig‘iladigan xato haqida", H2)]
    it = R["iteration"]
    s += [P("Oxirgi savol alohida e’tiborga loyiq, chunki u mening eng katta umidimni "
            "sindirdi. Beshinchi nashr uchun men 10 million qadamli ko‘paytirish "
            "zanjirini o‘lchadim: har qadamda son (1 − 10<sup>−7</sup>) ga ko‘paytiriladi, "
            "natija e<sup>−1</sup> = 0.367879 bo‘lishi kerak."),
          table([["Holat", "Natija", "Nisbiy xato"],
                 ["float32 holat", f"{it['f32']:.6f}", pct(it["f32_rel"])],
                 ["BZT-R32 holat", f"{it['ring32_state']:.6f}", pct(it["ring32_rel"])],
                 ["binary64 holat", f"{it['double']:.6f}", g(it["double_rel"], 2)],
                 ["binary64 + BZT-R32 faqat yozishda", f"{it['ring_store']:.6f}",
                  g(it["ring_store_rel"], 2)]],
                [0.44, 0.30, 0.26], align={1: "CENTER", 2: "CENTER"}, highlight=[1]),
          P("Jadval 12.2. 10 000 000 qadamli ko‘paytirish zanjiri.", CAP),
          P(f"BZT-R32 xatoni {pct(it['f32_rel'])} dan {pct(it['ring32_rel'])} ga "
            "tushiradi — bu yaxshi, lekin muammoni hal qilmaydi. Sababi oddiy: har "
            "qadamda holat yaxlitlanadi, va 10 million yaxlitlash yig‘ilib ketadi. "
            "Format bu yerda yordam bera olmaydi, chunki u har qadamda ishlatiladi. "
            "Yechim boshqa joyda: holatni kengaytirish (double) yoki Kahan yig‘indisi. "
            "Oxirgi qator shuni ko‘rsatadiki, agar BZT faqat <i>yozish</i> bosqichida "
            "ishlatilsa, xato 7·10<sup>−7</sup> darajasida qoladi — ya’ni format "
            "saqlash uchun yaroqli, arifmetika uchun emas."),
          callout("<b>Muhim saboq.</b> Formatni hisoblash bilan aralashtirmaslik kerak. "
                  "BZT-R32 — saqlash formati. U yig‘iladigan xatoni kamaytiradi, lekin "
                  "yo‘q qilmaydi; buning uchun algoritmik yechim kerak.", "note"),
          PageBreak()]
    return s


# ================================================================  V qism
def part5():
    S = R["science"]
    s = part_page("V", "Fan va chegaralar",
                  "Oxirgi qism eng qiyom qismi: bu nazariya fanga nima beradi? "
                  "Men olti aniq misolni o‘lchayman, keyin yutuqlarni sanayman, "
                  "keyin rad etilgan da’volarni bir joyga yig‘aman.",
                  ["Fanlarda: olti misol",
                   "Fan uchun yutuqlar va ularning chegarasi",
                   "Rad etilgan da’volar va keyingi qadamlar"])

    # ---------------- 13
    s += chapter("BOB 13 · FANLARDA", "Olti misol",
                 "Bu bobda men BZT-R32 ni olti turli hisobga qo‘lladim. Misollar "
                 "o‘ylab topilgan emas: har biri darslik formulasidan olingan va shu "
                 "kompyuterda hisoblangan.")
    rows = [["Misol", "qoldiq d", "float32 xatosi", "BZT-R32 xatosi", "yutuq"]]
    cases = [("Matematika: 1 − 10⁻¹⁰", "math"), ("Kosmos: 7 TeV proton", "lhc"),
             ("Gravitatsiya: Yer soati", "grav"), ("Neyrobiologiya: sinaps izi", "neuro"),
             ("Genetika: nusxalash xatosi", "dna"), ("Sun’iy intellekt: softmax", "ai")]
    for name, key in cases:
        c = S[key]
        gain = "∞" if c["ring"] == 0 else (f"{c['f32'] / c['ring']:.0f}×"
                                           if c["f32"] > 0 else "—")
        rows.append([name, g(c["d"], 2), pct(c["f32"], 2) if c["f32"] < 1 else "100%",
                     "0 (aynan)" if c["ring"] == 0 else g(c["ring"], 2), gain])
    s += [table(rows, [0.30, 0.17, 0.18, 0.20, 0.15],
                align={1: "CENTER", 2: "CENTER", 3: "CENTER", 4: "CENTER"}),
          P("Jadval 13.1. Olti fan misoli. Xato qoldiqqa nisbatan olingan; «0 (aynan)» "
            "— I11 teoremasi bo‘yicha xatosiz tiklash.", CAP),
          figure(fig_science(),
                 "13-rasm. Olti misolda nisbiy xato. Ko‘k — float32, oltin — BZT-R32. "
                 "Logarifmik shkala."),
          P("Kosmos: yorug‘lik tezligiga yaqin proton", H2),
          P(f"LHC da proton 7 TeV gacha tezlashtiriladi. Uning Lorentz omili "
            f"γ = E/mc² = {S['lhc_gamma']:.0f}, demak 1 − β ≈ 1/(2γ²) = "
            f"{g(S['lhc']['d'], 2)}. float32 bu sonni birlikdan ajratmaydi va 100% "
            "xato beradi. BZT-R32 esa qoldiqni to‘liq aniqlikda saqlaydi. "
            "Bu yerda gap shundaki, fizik uchun muhim kattalik aynan 1 − β: u "
            "vaqt kengayishi va uzunlik qisqarishini belgilaydi, v ning o‘zi emas."),
          P("Gravitatsiya: bir sutkada 60 mikrosekund", H2),
          P(f"Yer sirtidagi soat uzoqdagi soatga nisbatan sekin yuradi: "
            f"GM/(Rc²) = {g(S['grav']['d'], 2)}. Bir sutkada bu "
            f"{S['grav_us_per_day']:.1f} mikrosekund. float32 uchun bu son birlik "
            "bilan bir xil; BZT-R32 uchun esa u to‘liq ma’noli son. GPS sun’iy "
            "yo‘ldoshlarining vaqt tuzatishlari aynan shu kattalik atrofida "
            "aylanadi, va u yerda har bir bit muhim."),
          P("Neyrobiologiya: nega bu misol boshqacha", H2),
          P(f"Sinaps izi exp(−dt/τ) qonuni bilan so‘nadi. dt = 0.1 ms, τ = 1000 s "
            f"bo‘lsa, bir qadamdagi so‘nish {g(S['neuro']['d'], 2)}. Bu yerda float32 "
            f"{pct(S['neuro']['f32'], 1)} xato beradi, BZT-R32 esa "
            f"{g(S['neuro']['ring'], 2)}. Lekin 12-bobdagi zanjir tajribasi shuni "
            "ko‘rsatdiki, agar bu ko‘paytirish millionlab marta takrorlansa, format "
            "yetarli emas: holat ham aniq bo‘lishi kerak. Demak bu misol formatning "
            "kuchini ham, chegarasini ham bir vaqtda ko‘rsatadi."),
          P("Sun’iy intellekt: log-ehtimollik", H2),
          P(f"10 sinfli softmax da bitta logit 20, qolganlari 0 bo‘lsa, eng katta "
            f"ehtimollik 1 − {g(S['ai']['d'], 2)} bo‘ladi. Yo‘qotish funksiyasi "
            f"−ln p = {g(S['ai_loss'][0], 2)}; float32 da u "
            f"{S['ai_loss'][1]:.1f} bo‘lib chiqadi, ya’ni butunlay yo‘qoladi. "
            "Amalda kutubxonalar buni log-softmax va log1p bilan hal qiladi — "
            "ya’ni ular ham qoldiqqa o‘tadi. BZT-R32 shu hiylani format darajasida "
            "bajaradi."),
          callout("<b>Nima uchun bu misollar muhim.</b> Ularning hammasida o‘lchanadigan "
                  "kattalik — birlikdan kichik masofa. Bu tasodif emas: tabiatning "
                  "ko‘p qonunlari «chegaraga yaqin» holatlarda chiziqli bo‘ladi, va "
                  "aynan shu yerda suzuvchi nuqta eng ko‘p yo‘qotadi."),
          PageBreak()]


    # ---------------- 14
    s += chapter("BOB 14 · YUTUQLAR", "Fan uchun nima beradi",
                 "Bu bobni men uzoq o‘ylab yozdim. Unda mag‘rurlanish yo‘q: "
                 "men nazariyaning haqiqiy hissasini sanayman va har biriga chegara "
                 "qo‘yaman.")
    items = [
        ("1. Qoldiq aniqligining isbotlangan chegarasi",
         "I2 va I3 teoremalari ikki formatning xatosini bir xil tilda yozadi: "
         "float32 uchun 2⁻²⁵/d, halqa uchun 2⁻²⁴. Bu ikki formula endi har qanday "
         "muhokamani almashtiradi: savol «qaysi format yaxshi» emas, «qaysi d da "
         "qaysi format yaxshi» bo‘ladi. Javob: d = 0.5.",
         "bu yangi matematika emas, balki ma’lum faktlarning aniq yozuvi."),
        ("2. Bepul bit kuzatuvi",
         "I5 teoremasi shuni ko‘rsatadiki, [0, 1) da ishlaydigan har qanday 32-bitli "
         "formatda bitta bit behuda turadi. Uni qoldiqqa berish hech qanday narx "
         "talab qilmaydi. Bu — format dizaynerlari uchun umumiy usul: avval "
         "ishlatilmayotgan bitni toping, keyin uni eng qimmatli ma’lumotga bering.",
         "usul faqat tor oraliqlarda ishlaydi; manfiy sonlarda bit yo‘q."),
        ("3. Tartib kaliti va uning 2⁻⁶⁴ aniqligi",
         "I8 va I9 teoremalari qoldiqdan qurilgan kalitning monotonligini va "
         "binary64 dan nozikroq ekanini isbotlaydi. Ma’lumotlar bazasi uchun bu "
         "amaliy natija: qoldiqlarni (tomon, qoldiq) juftligida saqlash indeksni "
         "buzmaydi va tartibni aniqroq qiladi.",
         "kalit 64 bit, ya’ni indeks hajmi o‘sadi."),
        ("4. Savdo teoremasi",
         "I12 bir vaqtda ham mutlaq, ham nisbiy aniqlikni tenglashtirib bo‘lmasligini "
         "ko‘rsatadi va kesishish nuqtasini beradi: d = 2⁻⁹. Bu raqam format "
         "tanlashni taxmin qilishdan qutqaradi.",
         "teorema 32 bit uchun; boshqa kengliklarda qayta hisoblash kerak."),
        ("5. O‘lchov protokoli va ochiq kod",
         "Kitobdagi har bir jadval bitta skript bilan qayta hosil bo‘ladi. "
         "Benchmark xatolari (allokatsiya, isinish, median) oldindan hisobga olingan. "
         "Bu — keyingi tadqiqotchilar uchun tayyor asos.",
         "hamma o‘lchov bitta stansiyada; boshqa apparatda raqamlar boshqacha."),
        ("6. Salbiy natijalar",
         "Universal siqish yo‘q (I6), geometriya yordam bermaydi (I10), 13 bit "
         "imkonsiz, 1 TB → 83 GB faqat kvantlash bilan va faqat ayrim ma’lumotlarda. "
         "Bu natijalar ham ilmiy natija: ular boshqalarni bir xil xatoga tushishdan "
         "saqlaydi.",
         "salbiy natija faqat tekshirilgan doirada kuchli."),
    ]
    for title, body, limit in items:
        s += [P(title, H2), P(body),
              P(f'<font name="SansSB" size="8" color="#8A93A8">CHEGARA</font> '
                f'<font color="#5B6478">{limit}</font>',
                ParagraphStyle("lim", parent=BODY, fontSize=8.8, leading=12.4,
                               leftIndent=10, spaceAfter=8))]
    s += [P("Men bu ro‘yxatni o‘qib chiqqanimda bir narsani payqadim: uning yarmi "
            "«yo‘q» haqida. Bu tasodif emas. Nazariya yetuklashgan sari unda "
            "qoladigan narsa kamayadi, lekin qolgan narsa mustahkam bo‘ladi. "
            "Beshinchi nashr shu yo‘lning oxiri emas, lekin men endi nimani "
            "isbotlaganimni va nimani isbotlamaganimni aniq bilaman."),
          P("Bu yutuqlarni qanday ishlatish kerak", H2),
          P("Agar o‘quvchi shu kitobdagi biror natijani o‘z ishida ishlatmoqchi bo‘lsa, "
            "men uchta shartni qo‘yaman. Birinchisi: formatni o‘z ma’lumotida "
            "tekshirsin, chunki bu kitobdagi o‘lchovlar sun’iy taqsimotlarda olingan. "
            "Ikkinchisi: xatoni qoldiqqa nisbatan o‘lchasin, aks holda BZT-R32 ning "
            "afzalligi ko‘rinmaydi ham, yo‘qoladi ham. Uchinchisi: natijani qaytarib "
            "yozsin, chunki faqat takrorlangan o‘lchov ishonchga loyiq."),
          P("Men o‘z hissamni kichik deb bilaman va shuni ochiq aytaman: bu yerda "
            "yangi matematika yo‘q. Bor narsa — aniqlikni to‘g‘ri joyga qo‘yish, buni "
            "isbotlash va qayerda foyda berishini ko‘rsatish. Ilm-fanda bunday ishlar "
            "kam tarqalgan, lekin ular keyingi ishlarning poydevori bo‘ladi. "
            "Shuning uchun men bu kitobni «nazariya» deb emas, «o‘lchangan asos» deb "
            "atashni afzal ko‘raman."),
          PageBreak()]

    # ---------------- 15
    s += chapter("BOB 15 · RAD ETILGAN", "O‘n da’vo va uch xato",
                 "Bu bob kitobning eng shafqatsiz qismi: unda men o‘zimning "
                 "da’volarimni birma-bir tekshiraman va qaysi biri o‘lganini yozaman.")
    rows = [["Da’vo (avvalgi nashrlar)", "Tekshiruv", "Hukm"],
            ["Universal siqish: har qanday ma’lumotni kichraytirish",
             "I6: entropiya chegarasi; tasodifiy baytlar zlib bilan 1.0003×",
             "Rad etildi"],
            ["1 TB → 83 GB (9.2 × 1.3 koeffitsiyent)",
             "9-bob: 4 bit + zlib silliq ma’lumotda 100×, tasodifiyda 7.5×",
             "Qisman, faqat kvantlash bilan"],
            ["27 bit → 13 bit",
             "I6: 13 bit 8 192 qiymat; 10⁹ uchun 29.9 bit kerak", "Imkonsiz"],
            ["float32 dan tezroq ishlaydi",
             "2-nashr o‘lchovi: yig‘indi sekinroq, taqqoslash teng", "Rad etildi"],
            ["Geometrik glif hisoblashni tezlashtiradi",
             "I10: biyeksiya entropiyani o‘zgartirmaydi", "Rad etildi"],
            ["Hech qachon xato bo‘lmaydi",
             "Xato chegarasi bor (2⁻²⁴), kafolat faqat 64 bitli nazoratda",
             "Rad etildi"],
            ["Kvant qurilmasini tezlashtiradi",
             "Hech qanday kvant qurilmasida sinalmagan", "Tekshirilmagan"],
            ["10¹⁰⁰⁰⁰ kabi sonlarni ham yadro-halqa bilan yozadi",
             "3-nashr: 6 xonali tana rejimida 10⁻³⁵ yo‘qoladi", "Rad etildi"],
            ["Superkompyuterda sinalgan",
             "Klaster hisobi yo‘q; faqat lokal o‘lchov", "Rad etildi"],
            ["Yangi sanoq sistemasi / yangi arifmetika",
             "Arifmetika o‘zgarmaydi; faqat saqlash parametri o‘zgaradi",
             "Rad etildi"]]
    s += [table(rows, [0.38, 0.44, 0.18])]
    s += [P("Jadval 15.1. O‘n da’vo va ularning hukmi.", CAP),
          P("Uchta xato", H2),
          P("Bundan tashqari uchta aniq hisoblash xatosi topildi. Ularni ham yozib "
            "qo‘yaman, chunki ular keyingi nashrda takrorlanmasligi kerak."),
          table([["Xato", "To‘g‘ri javob"],
                 ["«1 − 10⁻⁶ aniqlik uchun 19 bit yetadi»",
                  "20 bit kerak: 2⁻¹⁹ = 1.9·10⁻⁶ &gt; 10⁻⁶, 2⁻²⁰ = 9.5·10⁻⁷ ≤ 10⁻⁶"],
                 ["«Halqa raqami bo‘yicha tartiblash mumkin»",
                  "Mumkin emas: million juftlikning 999 986 tasida raqam teng (8-bob)"],
                 ["«Halqa mantissasi 20 bit»",
                  "6 o‘nlik xona uchun ⌈log₂10⁶⌉ = 20 bit; 5 xona uchun 17 bit"]],
                [0.46, 0.54]),
          P("Jadval 15.2. Uch hisoblash xatosi va tuzatish.", CAP),
          P("Men bu ro‘yxatni kitobga qo‘yishdan uyalmadim, aksincha faxrlandim. "
            "Ilmiy ishning qiymati uning xatosizligida emas, xatolarini topa olishida. "
            "Agar o‘quvchi shu jadvaldagi biror qatorni qayta tekshirsa va men "
            "yana adashgan bo‘lsam, keyingi nashrda uni ham shu yerga qo‘shaman."),
          PageBreak()]

    # ---------------- 16
    s += chapter("BOB 16 · KEYINGI QADAM", "Nima hali qilinmagan",
                 "Bu bob — reja, va’da emas. Har bir band uchun nima kerakligini "
                 "yozaman, shunda o‘quvchi qaysi bandni o‘zi bajara olishini biladi.")
    rows = [["Band", "Holat", "Nima kerak"],
            ["T1. Model og‘irliklarini siqish", "Bajarilmadi", "Haqiqiy neyron tarmoq va GPU"],
            ["T2. Datchik ma’lumotlari", "Bajarilmadi", "Haqiqiy datchik yozuvlari (ochiq dataset)"],
            ["T3. Tezlik", "Bajarildi", "— (10-bob)"],
            ["T4. Kvant qurilmasi", "Bajarilmadi", "Qurilma yoki bulut API kaliti"],
            ["T5. Odam o‘qishi (glif)", "Bajarilmadi", "30 ko‘ngilli va etik ruxsat"],
            ["T6. Real loyihada qo‘llash", "Bajarilmadi", "Ochiq kodli loyiha va uning testlari"],
            ["T7. Katta hajm (1 TB)", "Qisman", "Disk va vaqt; 1 mln son bilan cheklandim"],
            ["T8. Boshqa apparatda takrorlash", "Bajarilmadi", "ARM yoki GPU bo‘lgan mashina"]]
    s += [table(rows, [0.36, 0.18, 0.46])]
    s += [P("Jadval 16.1. Sakkiz band va ularning holati.", CAP),
          P("Men T1 va T2 ni eng muhim deb hisoblayman, chunki aynan ular nazariyaning "
            "amaliy qiymatini ko‘rsatadi. Model og‘irliklari va datchik signallari "
            "tabiatan qoldiqqa boy: ularning ko‘pchiligi nolga yoki chegaraga yaqin. "
            "Agar o‘sha yerda BZT-R32 2–5 barobar aniqlik bersa, bu nazariyaning "
            "haqiqiy yutug‘i bo‘ladi. Agar bermasa — men buni ham yozaman."),
          P("Yakun so‘zi", H2),
          P("Men bu kitobni yopayotganda bir savol bilan qoldim: nega men to‘rt nashr "
            "davomida o‘z g‘oyamni himoya qildim? Javob oddiy — g‘oya mening, va uni "
            "yo‘qotish qo‘rqinchli tuyulgan. Lekin beshinchi nashrda men shuni "
            "tushundimki, g‘oyani himoya qilishning eng yaxshi yo‘li — uni "
            "tekshirishga berish. Shuning uchun bu kitobda o‘n da’vo rad etilgan, "
            "uch xato tan olingan va o‘n bir savolga «ochiq» deb javob berilgan."),
          P("Qolgan narsa kam emas: ikki tomonlama yozuv, uning isbotlangan xato "
            "chegarasi, tartib kaliti, o‘n sakkiz barobar tez packer va olti fan "
            "misoli. Men buni beshinchi nashrning haqiqiy yuki deb hisoblayman."),
          PageBreak()]
    return s
def back_matter():
    s = []
    s += chapter("ILOVA A", "Kod",
                 "Quyida formatning to‘liq yadrosi keltirilgan. Bu kod kitobdagi "
                 "barcha o‘lchovlarda ishlatilgan va testlar bilan qoplangan.")
    s += [code(
        "import struct\n"
        "\n"
        "SIGN = 1 &lt;&lt; 31\n"
        "LOW  = SIGN - 1\n"
        "\n"
        "def f32_bits(v):\n"
        "    return struct.unpack('&lt;I', struct.pack('&lt;f', v))[0]\n"
        "\n"
        "def bits_f32(b):\n"
        "    return struct.unpack('&lt;f', struct.pack('&lt;I', b &amp; 0xFFFFFFFF))[0]\n"
        "\n"
        "def split(x):\n"
        "    if not (0.0 &lt;= x &lt; 1.0):\n"
        "        raise ValueError('domain [0, 1)')\n"
        "    return (0, x) if x &lt;= 0.5 else (1, 1.0 - x)\n"
        "\n"
        "def encode(x):\n"
        "    s, d = split(x)\n"
        "    return (s &lt;&lt; 31) | (f32_bits(d) &amp; LOW)\n"
        "\n"
        "def decode(code):\n"
        "    d = bits_f32(code &amp; LOW)\n"
        "    return d if not (code &amp; SIGN) else 1.0 - d\n"
        "\n"
        "HALF = 0x3F000000            # float32 bits of 0.5\n"
        "\n"
        "def order_key(x):            # 32-bit, monotone, ties at 2**-24\n"
        "    s, d = split(x)\n"
        "    raw = f32_bits(d) &amp; LOW\n"
        "    return raw if s == 0 else 2 * HALF - raw\n"
        "\n"
        "def order_key64(x):          # exact 64-bit key from (side, dist)\n"
        "    s, d = split(x)\n"
        "    num, den = float(d).as_integer_ratio()\n"
        "    q = (num &lt;&lt; 64) // den\n"
        "    return q if s == 0 else (1 &lt;&lt; 64) - q"),
          P("A.1 ro‘yxat. BZT-R32 yadrosi (Python, taxminan 30 satr).", CAP),
          P("Kod ataylab qisqa. Unda hech qanday optimallashtirish yo‘q: maqsad — "
            "formatni o‘qish va tekshirish oson bo‘lishi. Tezlik kerak bo‘lsa, "
            "10-bobdagi C++ varianti ishlatiladi."),
          P("Testlar", H2),
          P("Format uchun 13 ta avtomatik test yozilgan. Ular domen tekshiruvi, xato "
            "chegarasi, pastki yarimda float32 bilan moslik, aynan tiklash sharti, "
            "kalit monotonligi, 2⁻⁶⁴ ajratish va kodning 32 bitliligi kabi xossalarni "
            "qoplaydi. Testlar kitob bilan birga tarqatiladi.")]

    s += [PageBreak()]
    s += chapter("ILOVA B", "Qayta hosil qilish",
                 "Bu kitobdagi har bir raqamni o‘quvchi o‘z kompyuterida qayta "
                 "hisoblashi mumkin. Quyida to‘liq tartib.")
    s += [P("Kerakli muhit", H2),
          P("Python 3.11 yoki yuqori, NumPy, Matplotlib, ReportLab, Pillow. "
            "C++ o‘lchovlari uchun g++ (C++17) va OpenMP. Hech qanday maxsus "
            "kutubxona, GPU yoki klaster kerak emas."),
          P("Buyruqlar", H2),
          code("cd bzt5\n"
               "python3 -m unittest discover -s tests -v      # 13 test\n"
               "python3 exp/run_all.py                        # barcha o‘lchovlar\n"
               "g++ -O3 -march=native -std=c++17 -fopenmp \\\n"
               "    bench/pack_bench.cpp -o bench/pack_bench\n"
               "./bench/pack_bench 50000000 5 4               # 10-bob\n"
               "python3 book5.py                              # PDF"),
          P("Fayllar", H2),
          table([["Fayl", "Nima qiladi"],
                 ["core/ring.py", "BZT-R32 kodek va tartib kalitlari"],
                 ["core/frame.py", "BZT-F: ixtiyoriy oraliq uchun format"],
                 ["exp/run_all.py", "barcha o‘lchovlar → out/results5.json"],
                 ["bench/pack_bench.cpp", "packing va tasodifiy murojaat o‘lchovi"],
                 ["tests/test_core5.py", "13 ta avtomatik test"],
                 ["book5.py", "shu PDF ni quradi"],
                 ["out/results5.json", "xom natijalar (kitob shundan o‘qiydi)"]],
                [0.34, 0.66]),
          P("Muhit", H2),
          table([["Parametr", "Qiymat"],
                 ["Protsessor", R["meta"]["cpu"]],
                 ["Oqimlar", str(R["meta"]["cores"])],
                 ["Tizim", R["meta"]["platform"]],
                 ["Sana", R["meta"]["date"]]], [0.3, 0.7]),
          P("Agar o‘quvchi boshqa apparatda boshqa raqam olsa, bu kutilgan natija: "
            "tezlik o‘lchovlari apparatga bog‘liq. Aniqlik o‘lchovlari esa "
            "platformaga bog‘liq emas, chunki ular IEEE 754 arifmetikasidan kelib "
            "chiqadi.")]

    s += [PageBreak()]
    s += chapter("ILOVA C", "Lug‘at",
                 "Kitobda ishlatilgan atamalar va ularning bir ma’noli ta’rifi.")
    s += [table([["Atama", "Ta’rif"],
                 ["Yadro, n", "Sonning butun qismi, n = ⌊x⌋"],
                 ["Kasr, f", "Sonning kasr qismi, f = x − n, 0 ≤ f &lt; 1"],
                 ["Qoldiq, d", "Chegaragacha masofa, d = 1 − f; ikki tomonlama yozuvda "
                               "d = min(x, 1 − x)"],
                 ["Halqa, H_k", "Qoldiqlar oralig‘i (1 − 10⁻ᵏ, 1 − 10⁻⁽ᵏ⁺¹⁾]"],
                 ["Tomon, s", "Son qaysi chegaraga yaqinligi: 0 — pastga, 1 — yuqoriga"],
                 ["BZT-R32", "Ikki tomonlama 32-bitli format; belgi biti tomon bayrog‘i"],
                 ["BZT-30", "10⁹ lik oraliq uchun 30-bitli offset formati"],
                 ["BZT-F", "Ixtiyoriy oraliq uchun frame-of-reference formati"],
                 ["Qoldiq aniqligi", "|x̂ − x| / d nisbati"],
                 ["Aynan tiklash", "decode(encode(x)) = x, xatosiz"],
                 ["Tartib kaliti", "Sonlarni tartiblash uchun butun sonli kalit"],
                 ["Yarim ulp", "Eng yaqin ikki son orasidagi masofaning yarmi"],
                 ["Frame of reference", "Bazani saqlab, undan farqni kodlash usuli"]],
                [0.26, 0.74])]

    s += [PageBreak()]
    s += chapter("ILOVA D", "Adabiyotlar",
                 "Men faqat o‘zim o‘qigan va kitobda ishlatgan manbalarni keltiraman. "
                 "To‘liq bibliografiya emas.")
    refs = [
        ("Shannon C. E.", "A Mathematical Theory of Communication", "1948",
         "Entropiya va kodlash chegarasi (I6)"),
        ("Sterbenz P. H.", "Floating-Point Computation", "1974",
         "Ayirishning xatosizligi (I11)"),
        ("Goldberg D.", "What Every Computer Scientist Should Know About "
         "Floating-Point Arithmetic", "1991", "float32 xatosi (I2, I3)"),
        ("IEEE 754-2019", "Standard for Floating-Point Arithmetic", "2019",
         "binary32 formati"),
        ("Kahan W.", "Further Remarks on Reducing Truncation Errors", "1965",
         "Yig‘iladigan xatoni kamaytirish (12.2)"),
        ("Morris R.", "Tapered Floating Point", "1971",
         "Aniqlikni kattalikka moslashtirish g‘oyasi"),
        ("Clenshaw C., Olver F.", "Beyond Floating Point", "1984",
         "Level-index arifmetikasi"),
        ("Gustafson J., Yonemoto I.", "Beating Floating Point at its Own Game: "
         "Posit Arithmetic", "2017", "Posit: 1 atrofida zichroq"),
        ("Lindstrom P.", "Fixed-Rate Compressed Floating-Point Arrays (ZFP)", "2014",
         "Blokli kvantlash (9-bob)"),
        ("Lemire D., Boytsov L.", "Decoding Billions of Integers per Second "
         "Through Vectorization", "2015", "Butun son packing tezligi (10-bob)"),
        ("Reed I., Solomon G.", "Polynomial Codes over Certain Finite Fields", "1960",
         "Xatoni tuzatuvchi kodlar (oldingi nashrlar)"),
        ("ISO/IEC 18004", "QR Code bar code symbology specification", "2015",
         "Optik kod sig‘imi (oldingi nashrlar)"),
    ]
    rows = [["Muallif", "Asar", "Yil", "Qayerda ishlatilgan"]]
    for a, t, y, u in refs:
        rows.append([a, f"<i>{t}</i>", y, u])
    s += [table(rows, [0.24, 0.40, 0.08, 0.28], align={2: "CENTER"}),
          P("D.1 jadval. Kitobda tilga olingan manbalar.", CAP),
          P("Men ataylab to‘liq bibliografiya bermadim: bu kitobning maqsadi "
            "adabiyot sharhi emas. Lekin har bir teorema yoki usul uchun uning "
            "ildizi qayerdan kelishini ko‘rsatdim. O‘quvchi chuqurroq bilmoqchi "
            "bo‘lsa, shu manbalardan boshlashi mumkin.")]

    # ---- colophon
    s += [PageBreak(), Spacer(1, 150)]
    s += [P("Kolofon", ParagraphStyle("col", parent=H1, alignment=TA_CENTER)),
          Spacer(1, 6),
          HRFlowable(width="18%", color=GOLD, thickness=1.2, hAlign="CENTER", spaceAfter=18),
          P("Bekzodjon Theory · beshinchi nashr",
            ParagraphStyle("c1", parent=BODY, alignment=TA_CENTER, fontName="SerifI",
                           fontSize=11, textColor=NAVY)),
          Spacer(1, 16),
          P("Matn: IBM Plex Serif · sarlavhalar: IBM Plex Sans · kod: IBM Plex Mono",
            ParagraphStyle("c2", parent=BODY, alignment=TA_CENTER, fontSize=8.8,
                           textColor=GREY)),
          P("Sahifa: A4 · 52 mm chegara · oltin va neft ko‘k ranglar",
            ParagraphStyle("c3", parent=BODY, alignment=TA_CENTER, fontSize=8.8,
                           textColor=GREY)),
          P("Rasmlar va jadvallar: muallif skriptlari bilan hosil qilingan",
            ParagraphStyle("c4", parent=BODY, alignment=TA_CENTER, fontSize=8.8,
                           textColor=GREY)),
          Spacer(1, 40),
          P("© Xudoyberdiyev Bekzodjon Xamroqul o‘g‘li, 2026",
            ParagraphStyle("c5", parent=BODY, alignment=TA_CENTER, fontSize=8.6,
                           textColor=INK)),
          P("Toshkent",
            ParagraphStyle("c6", parent=BODY, alignment=TA_CENTER, fontSize=8.6,
                           textColor=INK))]
    return s


def main():
    _setup_mpl()
    story = []
    story += front_matter()
    story += part1()
    story += part2()
    story += part3()
    story += part4()
    story += part5()
    story += back_matter()
    path = os.path.join(OUT, "Bekzodjon_Theory_5_nashr.pdf")
    doc = Book(path)
    doc.multiBuild(story)
    print(f"-> {path}")


if __name__ == "__main__":
    main()

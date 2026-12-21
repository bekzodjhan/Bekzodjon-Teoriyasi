"""YGÖABT — Yagona Geometrik Ölchov Algebra Alifmetika Algoritm
Astronomiya AI Avtomatik Bekzodjon Teoriyasi.

Bitta son = bitta dumaloq belgi (glyph). Belgi soat kabi ishlaydi:

    N = Σ d_k · 10^k

    k = 0 .. 9   -> halqa k,  burchak θ = -90° + 36°·d_k
    k ≥ 10       -> nur  j=k-10, burchak θ = -90° + 36°·d_k,
                    uzunlik L_j = L0 + j·ΔL

Ya'ni: radius (halqa) — o'nlik darajani, burchak — raqamni bildiradi.
10 halqa × 10 pozitsiya = 100 katak ichkarida; 100 katakdan keyin
"quyosh nurlari" boshlanadi va har bir yangi daraja uzunroq nur qo'shadi.

Bu modul: spec (matematik tavsif) → SVG/PNG, va spec → son (qaytarish).
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

BG = "#07080F"
PANEL = "#141726"
INK = "#E8EAF6"
MUTED = "#8A8FA8"
GRID = "#2A2F45"

PALETTE = ["#6D5EFC", "#22D3EE", "#34D399", "#FBBF24", "#FB7185",
           "#A78BFA", "#60A5FA", "#F472B6", "#4ADE80", "#F97316"]
DASH = ["", "10 6", "2 5", "18 4 3 4", "6 3", "12 4 2 4 2 4", "3 3", "14 5", "8 3 2 3", "5 5"]
STYLE = ["qattiq", "uzuq", "nuqta", "uzun-uzuq", "kalta-uzuq",
         "aralash", "zich-nuqta", "juft", "uchlik", "besh"]

R_INNER = 30.0
R0 = 70.0
DR = 30.0
RINGS = 10
R_OUT = 360.0
L0 = 26.0
DL = 16.0


@dataclass
class Mark:
    order: int
    digit: int
    angle: float
    inner: float
    outer: float
    color: str
    dash: str
    width: float
    ticks: int
    kind: str


@dataclass
class Spec:
    number: int
    digits: list[int]
    marks: list[Mark] = field(default_factory=list)

    def rings(self):
        return [m for m in self.marks if m.kind == "ring"]

    def rays(self):
        return [m for m in self.marks if m.kind == "ray"]


def digits_of(n: int) -> list[int]:
    if n < 0:
        raise ValueError("YGÖABT faqat nomanfiy sonlar uchun")
    if n == 0:
        return [0]
    out = []
    while n:
        out.append(n % 10)
        n //= 10
    return out


def angle_of(digit: int) -> float:
    return -90.0 + 36.0 * digit


def spec(n: int) -> Spec:
    digits = digits_of(n)
    marks = []
    for k in range(max(RINGS, len(digits))):
        d = digits[k] if k < len(digits) else 0
        if k < RINGS:
            marks.append(Mark(k, d, angle_of(d), R0 + k * DR - 26.0, R0 + k * DR,
                              PALETTE[k % len(PALETTE)], DASH[k % len(DASH)],
                              1.6 + 0.22 * k, k + 1, "ring"))
        else:
            j = k - RINGS
            marks.append(Mark(k, d, angle_of(d), R_OUT, R_OUT + L0 + DL * j,
                              PALETTE[k % len(PALETTE)], "", 3.0, j + 1, "ray"))
    return Spec(n, digits, marks)


def to_number(sp: Spec) -> int:
    return sum(m.digit * 10 ** m.order for m in sp.marks)


def spec_text(sp: Spec) -> str:
    parts = [f"N={sp.number}"]
    parts += [f"R{m.order}={m.digit}" for m in sp.rings()]
    parts += [f"Y{m.order}={m.digit}" for m in sp.rays()]
    return ";".join(parts)


def parse_text(text: str) -> Spec:
    fields = dict(p.split("=") for p in text.strip().split(";"))
    sp = spec(int(fields.pop("N")))
    for m in sp.marks:
        key = f"R{m.order}" if m.kind == "ring" else f"Y{m.order}"
        if key in fields:
            m.digit = int(fields[key])
            m.angle = angle_of(m.digit)
    return sp


def _xy(cx, cy, r, angle):
    a = math.radians(angle)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def _fmt(n: int) -> str:
    s = str(n)
    out = []
    while len(s) > 3:
        out.append(s[-3:])
        s = s[:-3]
    out.append(s)
    return " ".join(reversed(out))


def _rgb(hex_color: str):
    return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))


# ── SVG ─────────────────────────────────────────────────────────────────
def render_svg(sp: Spec, path: str, size: int = 1100) -> str:
    cx = cy = size / 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
           f'viewBox="0 0 {size} {size}">',
           f'<rect width="{size}" height="{size}" fill="{BG}"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{R_OUT + 6}" fill="{PANEL}" opacity="0.45"/>']

    for m in sp.rings():
        r = m.outer
        dash = f' stroke-dasharray="{m.dash}"' if m.dash else ""
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{m.color}" '
                   f'stroke-width="{m.width:.2f}" opacity="0.55"{dash}/>')
        for t in range(m.ticks):
            a = -90 + 360.0 * t / m.ticks
            x1, y1 = _xy(cx, cy, r + 3, a)
            x2, y2 = _xy(cx, cy, r + 7, a)
            out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                       f'stroke="{m.color}" stroke-width="1.2" opacity="0.8"/>')

    out.append(f'<circle cx="{cx}" cy="{cy}" r="{R_INNER}" fill="none" stroke="{PALETTE[0]}" '
               f'stroke-width="1.6" opacity="0.55"/>')

    for m in sp.marks:
        if m.digit == 0:
            x, y = _xy(cx, cy, m.outer, -90)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="none" '
                       f'stroke="{m.color}" stroke-width="1.2" opacity="0.7"/>')
            continue
        x1, y1 = _xy(cx, cy, m.inner, m.angle)
        x2, y2 = _xy(cx, cy, m.outer, m.angle)
        if m.kind == "ring":
            out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                       f'stroke="{m.color}" stroke-width="4" stroke-linecap="round"/>')
            out.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="5" fill="{m.color}"/>')
        else:
            out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                       f'stroke="{m.color}" stroke-width="3" stroke-linecap="round"/>')
            out.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="4.5" fill="{m.color}"/>')

    out.append(f'<text x="{cx}" y="52" fill="{INK}" font-size="42" font-weight="bold" '
               f'font-family="DejaVu Sans, sans-serif" text-anchor="middle">{_fmt(sp.number)}</text>')
    out.append(f'<text x="{cx}" y="{size - 54}" fill="{INK}" font-size="22" '
               f'font-family="DejaVu Sans, sans-serif" text-anchor="middle">'
               f'YGÖABT · 1 belgi = 1 son</text>')
    out.append(f'<text x="{cx}" y="{size - 26}" fill="{MUTED}" font-size="15" '
               f'font-family="DejaVu Sans, sans-serif" text-anchor="middle">'
               f'Bekzodjon Teoriyasi · halqa = daraja, burchak = raqam</text>')
    out.append("</svg>")
    text = "\n".join(out)
    with open(path, "w") as f:
        f.write(text)
    return path


# ── PNG (Pillow) ────────────────────────────────────────────────────────
def _font(size: int, bold: bool = False):
    from PIL import ImageFont
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        p = os.path.join(base, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _dashed_ring(draw, cx, cy, r, color, width, pattern):
    if not pattern:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color,
                     width=max(1, int(round(width))))
        return
    pat = [float(p) for p in pattern.split()]
    circ = 2 * math.pi * r
    pos, idx, on = 0.0, 0, True
    while pos < circ:
        seg = pat[idx % len(pat)]
        end = min(pos + seg, circ)
        if on and end > pos:
            a0 = -90 + 360.0 * pos / circ
            a1 = -90 + 360.0 * end / circ
            draw.arc([cx - r, cy - r, cx + r, cy + r], start=a0, end=a1,
                     fill=color, width=max(1, int(round(width))))
        pos = end
        idx += 1
        on = not on


def render_png(sp: Spec, path: str, size: int = 1100) -> str:
    from PIL import Image, ImageDraw
    cx = cy = size / 2
    img = Image.new("RGB", (size, size), BG)
    d = ImageDraw.Draw(img, "RGBA")

    d.ellipse([cx - R_OUT - 6, cy - R_OUT - 6, cx + R_OUT + 6, cy + R_OUT + 6],
              fill=(20, 23, 38, 120))

    for m in sp.rings():
        col = _rgb(m.color)
        _dashed_ring(d, cx, cy, m.outer, col + (150,), m.width, m.dash)
        for t in range(m.ticks):
            a = math.radians(-90 + 360.0 * t / m.ticks)
            d.line([cx + (m.outer + 3) * math.cos(a), cy + (m.outer + 3) * math.sin(a),
                    cx + (m.outer + 7) * math.cos(a), cy + (m.outer + 7) * math.sin(a)],
                   fill=col + (200,), width=1)

    d.ellipse([cx - R_INNER, cy - R_INNER, cx + R_INNER, cy + R_INNER],
              outline=_rgb(PALETTE[0]) + (150,), width=2)

    for m in sp.marks:
        col = _rgb(m.color)
        if m.digit == 0:
            x, y = cx + m.outer * math.cos(math.radians(-90)), cy + m.outer * math.sin(math.radians(-90))
            d.ellipse([x - 2.4, y - 2.4, x + 2.4, y + 2.4], outline=col + (180,), width=1)
            continue
        a = math.radians(m.angle)
        x1, y1 = cx + m.inner * math.cos(a), cy + m.inner * math.sin(a)
        x2, y2 = cx + m.outer * math.cos(a), cy + m.outer * math.sin(a)
        d.line([x1, y1, x2, y2], fill=col, width=4 if m.kind == "ring" else 3)
        rr = 5 if m.kind == "ring" else 4.5
        d.ellipse([x2 - rr, y2 - rr, x2 + rr, y2 + rr], fill=col)

    d.text((cx, 52), _fmt(sp.number), font=_font(42, True), fill=INK, anchor="mm")
    d.text((cx, size - 54), "YGÖABT · 1 belgi = 1 son", font=_font(22), fill=INK, anchor="mm")
    d.text((cx, size - 26), "Bekzodjon Teoriyasi · halqa = daraja, burchak = raqam",
           font=_font(15), fill=MUTED, anchor="mm")

    img.save(path)
    return path


# ── legenda ─────────────────────────────────────────────────────────────
def render_legend(out_dir: str):
    from PIL import Image, ImageDraw
    W, H = 1200, 900
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((40, 40), "YGÖABT darajalar shkalasi", font=_font(34, True), fill=INK)
    d.text((40, 88), "har bir daraja — bitta halqa, bitta rang, bitta naqsh, +1 belgi",
           font=_font(17), fill=MUTED)

    ox, oy, r = 230, 480, 150
    d.ellipse([ox - r, oy - r, ox + r, oy + r], outline=GRID, width=2)
    for i in range(10):
        a = math.radians(-90 + 36 * i)
        d.line([ox + (r - 14) * math.cos(a), oy + (r - 14) * math.sin(a),
                ox + r * math.cos(a), oy + r * math.sin(a)], fill=INK, width=2)
        d.text((ox + (r + 22) * math.cos(a), oy + (r + 22) * math.sin(a)), str(i),
               font=_font(16, True), fill=INK, anchor="mm")
    d.text((ox, oy), "burchak\n= raqam", font=_font(15), fill=MUTED, anchor="mm", align="center")
    d.text((ox, oy + r + 60), "36° × raqam", font=_font(16), fill=INK, anchor="mm")

    x0, y0 = 520, 170
    d.text((x0 - 40, y0 - 34), "daraja   halqa   uslub", font=_font(15, True), fill=MUTED)
    for k in range(10):
        y = y0 + k * 62
        col = _rgb(PALETTE[k])
        _dashed_ring(d, x0 + 60, y + 14, 22, col + (255,), 1.6 + 0.22 * k, DASH[k])
        d.text((x0 - 6, y + 14), f"10^{k}", font=_font(15, True), fill=INK, anchor="rm")
        d.text((x0 + 100, y + 14), f"{STYLE[k]}  ·  {k + 1} belgi",
               font=_font(15), fill=INK, anchor="lm")

    d.text((900, 130), "100 katakdan keyin", font=_font(15, True), fill=MUTED)
    for j in range(4):
        y = 200 + j * 80
        col = _rgb(PALETTE[(10 + j) % 10])
        d.line([900, y, 900 + 60 + j * 26, y], fill=col, width=4)
        d.ellipse([900 + 60 + j * 26 - 5, y - 5, 900 + 60 + j * 26 + 5, y + 5], fill=col)
        d.text((900, y + 20), f"10^{10 + j}", font=_font(14), fill=INK)

    d.text((40, H - 60), "1 YGÖABT = 1 to'liq belgi = 1 son", font=_font(18, True), fill=INK)
    png = os.path.join(out_dir, "ygoabt_legend.png")
    img.save(png)

    svg = os.path.join(out_dir, "ygoabt_legend.svg")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             f'<rect width="{W}" height="{H}" fill="{BG}"/>',
             f'<text x="40" y="52" fill="{INK}" font-size="34" font-weight="bold" '
             f'font-family="DejaVu Sans, sans-serif">YGÖABT darajalar shkalasi</text>',
             f'<text x="40" y="100" fill="{MUTED}" font-size="17" font-family="DejaVu Sans, sans-serif">'
             f'har bir daraja — bitta halqa, bitta rang, bitta naqsh, +1 belgi</text>',
             f'<circle cx="{ox}" cy="{oy}" r="{r}" fill="none" stroke="{GRID}" stroke-width="2"/>']
    for i in range(10):
        a = math.radians(-90 + 36 * i)
        parts.append(f'<line x1="{ox + (r - 14) * math.cos(a):.1f}" y1="{oy + (r - 14) * math.sin(a):.1f}" '
                     f'x2="{ox + r * math.cos(a):.1f}" y2="{oy + r * math.sin(a):.1f}" '
                     f'stroke="{INK}" stroke-width="2"/>')
        parts.append(f'<text x="{ox + (r + 22) * math.cos(a):.1f}" y="{oy + (r + 22) * math.sin(a) + 5:.1f}" '
                     f'fill="{INK}" font-size="16" font-family="DejaVu Sans, sans-serif" '
                     f'text-anchor="middle">{i}</text>')
    parts.append(f'<text x="{ox}" y="{oy + r + 60}" fill="{INK}" font-size="16" '
                 f'font-family="DejaVu Sans, sans-serif" text-anchor="middle">36° × raqam</text>')
    for k in range(10):
        y = y0 + k * 62
        dash = f' stroke-dasharray="{DASH[k]}"' if DASH[k] else ""
        parts.append(f'<circle cx="{x0 + 60}" cy="{y + 14}" r="22" fill="none" stroke="{PALETTE[k]}" '
                     f'stroke-width="{1.6 + 0.22 * k:.2f}"{dash}/>')
        parts.append(f'<text x="{x0 - 6}" y="{y + 19}" fill="{INK}" font-size="15" font-weight="bold" '
                     f'font-family="DejaVu Sans, sans-serif" text-anchor="end">10^{k}</text>')
        parts.append(f'<text x="{x0 + 100}" y="{y + 19}" fill="{INK}" font-size="15" '
                     f'font-family="DejaVu Sans, sans-serif">{STYLE[k]} · {k + 1} belgi</text>')
    for j in range(4):
        y = 200 + j * 80
        col = PALETTE[(10 + j) % 10]
        parts.append(f'<line x1="900" y1="{y}" x2="{900 + 60 + j * 26}" y2="{y}" stroke="{col}" '
                     f'stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<circle cx="{900 + 60 + j * 26}" cy="{y}" r="5" fill="{col}"/>')
        parts.append(f'<text x="900" y="{y + 24}" fill="{INK}" font-size="14" '
                     f'font-family="DejaVu Sans, sans-serif">10^{10 + j}</text>')
    parts.append(f'<text x="40" y="{H - 50}" fill="{INK}" font-size="18" font-weight="bold" '
                 f'font-family="DejaVu Sans, sans-serif">1 YGÖABT = 1 to\'liq belgi = 1 son</text>')
    parts.append("</svg>")
    with open(svg, "w") as f:
        f.write("\n".join(parts))
    return png, svg


# ── sxema ───────────────────────────────────────────────────────────────
def render_scheme(out_dir: str):
    from PIL import Image, ImageDraw
    W, H = 1400, 620
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((50, 40), "YGÖABT ↔ Bekzodjon Teoriyasi: yaxlit sxema", font=_font(32, True), fill=INK)
    d.text((50, 84), "son → geometriya → bit → saqlash, va teskari", font=_font(17), fill=MUTED)

    boxes = [
        (50, "SON N", "10 123 456 789", PALETTE[0]),
        (390, "YGÖABT", "halqa = daraja\nburchak = raqam", PALETTE[1]),
        (730, "BZT-30", "offset + 30 bit\n3.75 bayt", PALETTE[2]),
        (1070, "SAQLASH", "fayl / tarmoq\n2.4x matnga", PALETTE[3]),
    ]
    bw, bh, by = 280, 220, 190
    for x, title, sub, col in boxes:
        c = _rgb(col)
        d.rounded_rectangle([x, by, x + bw, by + bh], radius=18,
                            fill=(20, 23, 38, 255), outline=c + (255,), width=2)
        d.text((x + bw / 2, by + 44), title, font=_font(24, True), fill=c, anchor="mm")
        d.multiline_text((x + bw / 2, by + 130), sub, font=_font(16), fill=INK,
                         anchor="mm", align="center")

    for i in range(3):
        x1 = boxes[i][0] + bw + 12
        x2 = boxes[i + 1][0] - 12
        y = by + bh / 2
        d.line([x1, y, x2 - 10, y], fill=MUTED, width=3)
        d.polygon([(x2, y), (x2 - 14, y - 8), (x2 - 14, y + 8)], fill=MUTED)

    d.line([1070 + bw / 2, by + bh + 24, 50 + bw / 2, by + bh + 24], fill=MUTED, width=2)
    d.polygon([(50 + bw / 2, by + bh + 24), (50 + bw / 2 + 14, by + bh + 16),
               (50 + bw / 2 + 14, by + bh + 32)], fill=MUTED)
    d.text(((50 + bw / 2 + 1070 + bw / 2) / 2, by + bh + 46), "o'qish (decode)",
           font=_font(15), fill=MUTED, anchor="mm")

    d.text((50, H - 86), "1 YGÖABT = 1 son · 10 halqa × 10 pozitsiya = 100 katak · keyin quyosh nurlari",
           font=_font(17), fill=INK)
    d.text((50, H - 50), "YGÖABT = Yagona Geometrik Ölchov Algebra Alifmetika Algoritm "
                         "Astronomiya AI Avtomatik", font=_font(14), fill=MUTED)

    png = os.path.join(out_dir, "ygoabt_scheme.png")
    img.save(png)

    svg = os.path.join(out_dir, "ygoabt_scheme.svg")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             f'<rect width="{W}" height="{H}" fill="{BG}"/>',
             f'<text x="50" y="60" fill="{INK}" font-size="32" font-weight="bold" '
             f'font-family="DejaVu Sans, sans-serif">YGÖABT ↔ Bekzodjon Teoriyasi: yaxlit sxema</text>',
             f'<text x="50" y="100" fill="{MUTED}" font-size="17" font-family="DejaVu Sans, sans-serif">'
             f'son → geometriya → bit → saqlash, va teskari</text>']
    for x, title, sub, col in boxes:
        parts.append(f'<rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="18" '
                     f'fill="{PANEL}" stroke="{col}" stroke-width="2"/>')
        parts.append(f'<text x="{x + bw / 2}" y="{by + 52}" fill="{col}" font-size="24" '
                     f'font-weight="bold" font-family="DejaVu Sans, sans-serif" '
                     f'text-anchor="middle">{title}</text>')
        for li, line in enumerate(sub.split("\n")):
            parts.append(f'<text x="{x + bw / 2}" y="{by + 120 + li * 26}" fill="{INK}" '
                         f'font-size="16" font-family="DejaVu Sans, sans-serif" '
                         f'text-anchor="middle">{line}</text>')
    for i in range(3):
        x1 = boxes[i][0] + bw + 12
        x2 = boxes[i + 1][0] - 12
        y = by + bh / 2
        parts.append(f'<line x1="{x1}" y1="{y}" x2="{x2 - 10}" y2="{y}" stroke="{MUTED}" stroke-width="3"/>')
        parts.append(f'<polygon points="{x2},{y} {x2 - 14},{y - 8} {x2 - 14},{y + 8}" fill="{MUTED}"/>')
    parts.append(f'<line x1="{1070 + bw / 2}" y1="{by + bh + 24}" x2="{50 + bw / 2}" '
                 f'y2="{by + bh + 24}" stroke="{MUTED}" stroke-width="2"/>')
    parts.append(f'<polygon points="{50 + bw / 2},{by + bh + 24} {50 + bw / 2 + 14},{by + bh + 16} '
                 f'{50 + bw / 2 + 14},{by + bh + 32}" fill="{MUTED}"/>')
    parts.append(f'<text x="{(50 + bw / 2 + 1070 + bw / 2) / 2}" y="{by + bh + 54}" fill="{MUTED}" '
                 f'font-size="15" font-family="DejaVu Sans, sans-serif" text-anchor="middle">'
                 f"o'qish (decode)</text>")
    parts.append(f'<text x="50" y="{H - 76}" fill="{INK}" font-size="17" '
                 f'font-family="DejaVu Sans, sans-serif">1 YGÖABT = 1 son · 10 halqa × 10 pozitsiya '
                 f'= 100 katak · keyin quyosh nurlari</text>')
    parts.append("</svg>")
    with open(svg, "w") as f:
        f.write("\n".join(parts))
    return png, svg


def main(argv):
    out_dir = "img"
    numbers = [0, 7, 42, 2026, 10_123_456_789, 10**15 + 1]
    for i, a in enumerate(argv):
        if a == "--out-dir" and i + 1 < len(argv):
            out_dir = argv[i + 1]
        if a == "--numbers" and i + 1 < len(argv):
            numbers = [int(x) for x in argv[i + 1].split(",")]
    os.makedirs(out_dir, exist_ok=True)
    for n in numbers:
        sp = spec(n)
        base = os.path.join(out_dir, f"ygoabt_{n}")
        render_svg(sp, base + ".svg")
        render_png(sp, base + ".png")
        print(f"{n}: {spec_text(sp)}")
    render_legend(out_dir)
    render_scheme(out_dir)
    print(f"legend + scheme -> {out_dir}")
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))

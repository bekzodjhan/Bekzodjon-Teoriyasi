"""YGÖABT poster — mukammal vizual ko'rinish (1600x1200).

    python3 poster.py [--out img/ygoabt_poster.png] [--scale 1]
"""
from __future__ import annotations

import argparse
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 1200

GOLD = (245, 196, 107)
GOLD2 = (226, 150, 46)
CYAN = (57, 198, 255)
CYAN2 = (110, 220, 255)
INK = (232, 234, 246)
MUTED = (150, 165, 195)
GREEN = (74, 222, 128)
PANEL = (9, 18, 38)
PANEL_EDGE = (48, 130, 200)

PALETTE = ["#6D5EFC", "#22D3EE", "#34D399", "#FBBF24", "#FB7185",
           "#A78BFA", "#60A5FA", "#F472B6", "#4ADE80", "#F97316"]

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def _font_dirs():
    """Directories that may hold DejaVu fonts, in search order.

    The old code only looked at the Debian path and crashed on any machine without it
    (e.g. a clean venv where only matplotlib bundles the fonts).
    """
    dirs = [FONT_DIR]
    try:
        import importlib.util
        spec = importlib.util.find_spec("matplotlib")
        if spec and spec.origin:
            dirs.append(os.path.join(os.path.dirname(spec.origin), "mpl-data", "fonts", "ttf"))
    except Exception:
        pass
    return dirs


def font(size: int, bold: bool = False, serif: bool = False):
    sans = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    serif_name = "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"
    names = [serif_name, sans] if serif else [sans]
    for directory in _font_dirs():
        for name in names:
            path = os.path.join(directory, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def rgb(hex_color: str, alpha: int = 255):
    c = tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return c + (alpha,)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background() -> Image.Image:
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp((2, 4, 12), (9, 18, 42), y / H))

    layer = Image.new("RGB", (W, H), (0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([W * 0.55, -260, W * 0.95, 260], fill=(18, 48, 120))
    ld.ellipse([-220, H * 0.55, 260, H + 200], fill=(30, 20, 80))
    ld.ellipse([W * 0.75, H * 0.6, W + 240, H + 240], fill=(10, 40, 90))
    layer = layer.filter(ImageFilter.GaussianBlur(130))
    img = ImageChops.screen(img, layer)

    rnd = random.Random(42)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(900):
        x, y = rnd.randrange(W), rnd.randrange(H)
        b = rnd.randint(70, 235)
        r = 0.6 if b < 150 else 1.1
        d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 25), 255))
    for _ in range(18):
        x, y = rnd.randrange(W), rnd.randrange(H)
        s = rnd.randint(6, 16)
        d.line([x - s, y, x + s, y], fill=(200, 220, 255, 120), width=1)
        d.line([x, y - s, x, y + s], fill=(200, 220, 255, 120), width=1)
    return img


def gold_text(img, xy, text, fnt, anchor="mm", glow=True):
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.text(xy, text, font=fnt, fill=255, anchor=anchor)

    if glow:
        g = mask.filter(ImageFilter.GaussianBlur(14))
        gl = Image.new("RGB", img.size, (0, 0, 0))
        gl.paste((255, 170, 60), (0, 0), g)
        img.paste(ImageChops.screen(img, gl), (0, 0))
        img.paste(ImageChops.screen(img, gl), (0, 0))

    grad = Image.new("RGB", img.size)
    gd = ImageDraw.Draw(grad)
    top = xy[1] - fnt.size
    bot = xy[1] + fnt.size * 0.7
    for y in range(max(0, int(top)), min(H, int(bot) + 1)):
        t = (y - top) / max(1.0, bot - top)
        gd.line([(0, y), (W, y)], fill=lerp(GOLD, GOLD2, t))
    img.paste(grad, (0, 0), mask)


def panel(draw, box, title, title_font, accent=CYAN):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=14,
                           fill=(PANEL[0], PANEL[1], PANEL[2], 215),
                           outline=accent + (170,), width=2)
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        draw.line([cx + sx * 6, cy, cx + sx * 30, cy], fill=GOLD + (220,), width=2)
        draw.line([cx, cy + sy * 6, cx, cy + sy * 30], fill=GOLD + (220,), width=2)
    draw.text((x0 + 18, y0 + 24), title, font=title_font, fill=GOLD, anchor="lm")
    draw.line([x0 + 18, y0 + 42, x1 - 18, y0 + 42], fill=accent + (90,), width=1)
    return y0 + 60


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def ring_icon(draw, cx, cy, r, color, width=2):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgb(color), width=width)
    draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=rgb(color))


def sun_icon(draw, cx, cy, r, color):
    c = rgb(color)
    draw.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], outline=c, width=2)
    for i in range(12):
        a = math.radians(i * 30)
        draw.line([cx + r * 0.55 * math.cos(a), cy + r * 0.55 * math.sin(a),
                   cx + r * math.cos(a), cy + r * math.sin(a)], fill=c, width=2)


def spiral_icon(draw, cx, cy, r, color):
    c = rgb(color)
    pts = []
    for i in range(80):
        t = i / 79 * 3.2 * math.pi
        rr = r * i / 79
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    draw.line(pts, fill=c, width=2)


def star_icon(draw, cx, cy, r, color, points=8):
    c = rgb(color)
    pts = []
    for i in range(points * 2):
        a = -math.pi / 2 + i * math.pi / points
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(pts, outline=c, width=2)


def check(draw, x, y, color=GREEN):
    draw.ellipse([x - 9, y - 9, x + 9, y + 9], outline=color + (255,), width=2)
    draw.line([x - 4, y, x - 1, y + 4], fill=color + (255,), width=2)
    draw.line([x - 1, y + 4, x + 5, y - 4], fill=color + (255,), width=2)


def emblem(img, draw, cx, cy, r):
    glow = Image.new("RGB", img.size, (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([cx - r * 1.5, cy - r * 1.5, cx + r * 1.5, cy + r * 1.5], fill=(40, 90, 180))
    glow = glow.filter(ImageFilter.GaussianBlur(45))
    img.paste(ImageChops.screen(img, glow), (0, 0))

    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD + (230,), width=2)
    draw.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62],
                 outline=CYAN + (220,), width=2)
    for rot in (0, 180):
        pts = []
        for i in range(3):
            a = math.radians(-90 + rot + i * 120)
            pts.append((cx + r * 0.92 * math.cos(a), cy + r * 0.92 * math.sin(a)))
        draw.polygon(pts, outline=GOLD + (240,), width=2)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=CYAN + (255,))


def draw_top(img, d):
    emblem(img, d, 105, 92, 52)
    d.text((105, 172), "Bekzodjon", font=font(20, True), fill=INK, anchor="mm")
    d.text((105, 196), "Teoriyasi", font=font(20, True), fill=INK, anchor="mm")

    gold_text(img, (800, 74), "YGÖABT", font(104, True, serif=True))
    d.text((800, 158), "Yagona Geometrik Ölchov · Algebra · Alifmetika · Algoritm",
           font=font(21), fill=INK, anchor="mm")
    d.text((800, 188), "Astronomiya · AI · Avtomatik · Bekzodjon Teoriyasi",
           font=font(21), fill=INK, anchor="mm")
    d.line([560, 212, 1040, 212], fill=GOLD + (120,), width=1)

    panel(d, (1210, 26, 1572, 200), "BZT tamoyili", font(19, True))
    quote = ["«Cheksizlik endi mavhum emas —", "u aniq, o'lchanadigan va",
             "hisoblanadigan haqiqatdir.»"]
    for i, line in enumerate(quote):
        d.text((1391, 92 + i * 26), line, font=font(16), fill=INK, anchor="mm")
    d.text((1545, 176), "— BZT", font=font(15, True), fill=GOLD, anchor="rm")


def draw_center(img, d):
    cx, cy = 800, 615
    r_in, r_out = 104, 360

    glow = Image.new("RGB", img.size, (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([cx - 430, cy - 430, cx + 430, cy + 430], fill=(18, 52, 120))
    gd.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], fill=(60, 40, 20))
    glow = glow.filter(ImageFilter.GaussianBlur(95))
    img.paste(ImageChops.screen(img, glow), (0, 0))

    grad = Image.radial_gradient("L").resize((2 * r_out, 2 * r_out))
    inv = ImageChops.invert(grad).point(lambda v: int(v * 0.42))
    blue = Image.new("RGB", inv.size, (36, 86, 170))
    img.paste(blue, (cx - r_out, cy - r_out), inv)

    # radial lattice
    for i in range(24):
        a = math.radians(i * 15)
        d.line([cx + r_in * math.cos(a), cy + r_in * math.sin(a),
                cx + r_out * math.cos(a), cy + r_out * math.sin(a)],
               fill=(120, 180, 255, 26), width=1)

    n_rings = 10
    for k in range(n_rings):
        r = r_in + (r_out - r_in) * k / (n_rings - 1)
        col = GOLD if (k % 2 == 0 or k == n_rings - 1) else CYAN
        alpha = 235 if k == n_rings - 1 else (190 if k % 2 == 0 else 150)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (alpha,),
                  width=2 if k in (0, n_rings - 1) else 1)
        for t in range(k + 1):
            a = math.radians(-90 + 360 * t / (k + 1))
            d.line([cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a),
                    cx + (r + 6) * math.cos(a), cy + (r + 6) * math.sin(a)],
                   fill=col + (200,), width=2)

    # outer rim glow + sun rays
    d.ellipse([cx - r_out - 4, cy - r_out - 4, cx + r_out + 4, cy + r_out + 4],
              outline=GOLD + (70,), width=6)
    for i in range(36):
        a = math.radians(i * 10)
        long = i % 3 == 0
        r0, r1 = r_out + 14, r_out + (40 if long else 24)
        d.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                cx + r1 * math.cos(a), cy + r1 * math.sin(a)],
               fill=GOLD + (210 if long else 140,), width=2 if long else 1)
        if long:
            x, y = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=GOLD + (255,))

    # core
    d.ellipse([cx - 72, cy - 72, cx + 72, cy + 72], fill=(6, 12, 28, 240),
              outline=GOLD + (255,), width=3)
    d.ellipse([cx - 58, cy - 58, cx + 58, cy + 58], outline=CYAN + (210,), width=2)
    gold_text(img, (cx, cy), "BZT", font(44, True, serif=True))

    for digit in range(10):
        a = math.radians(-90 + 36 * digit)
        rr = 88
        d.text((cx + rr * math.cos(a), cy + rr * math.sin(a)), str(digit),
               font=font(15, True), fill=CYAN2, anchor="mm")

    # yuqori darajalar — nur uchlarida
    for ang, exp in ((-35, 12), (35, 15), (145, 21), (215, 18)):
        a = math.radians(ang)
        rr = r_out + 62
        sup = "".join("⁰¹²³⁴⁵⁶⁷⁸⁹"[int(c)] for c in str(exp))
        d.text((cx + rr * math.cos(a), cy + rr * math.sin(a)),
               f"10{sup}", font=font(16, True), fill=GOLD, anchor="mm")

    d.text((cx, 236), "10 halqa × 10 pozitsiya = 100 katak",
           font=font(15, True), fill=GOLD, anchor="mm")


def draw_left(img, d):
    x0, x1 = 40, 392

    y = panel(d, (x0, 214, x1, 500), "Ichki darajalar (100 ichida)", font(18, True))
    for i in range(10):
        col, row = i % 2, i // 2
        cx = x0 + 42 + col * 168
        cy = y + 16 + row * 36
        ring_icon(d, cx, cy, 9 + i * 0.7, PALETTE[i], 2)
        d.text((cx + 22, cy), f"{10 * (i + 1)} — {10 * (i + 1)} birlik",
               font=font(12), fill=INK, anchor="lm")
    d.text(((x0 + x1) / 2, 482), "Har 10 birlik — bitta yangi chiziq",
           font=font(12, True), fill=GOLD, anchor="mm")

    y = panel(d, (x0, 514, x1, 700), "Yuzlikdan keyingi darajalar", font(18, True))
    ring_icon(d, x0 + 44, y + 34, 18, PALETTE[0], 2)
    d.text((x0 + 76, y + 22), "100 — ichki aylana to'liq", font=font(13, True), fill=INK)
    d.text((x0 + 76, y + 42), "tashqi chiziq qo'shiladi", font=font(12), fill=MUTED)
    sun_icon(d, x0 + 44, y + 98, 20, "#FBBF24")
    d.text((x0 + 76, y + 86), "100+ — quyosh nuri", font=font(13, True), fill=INK)
    d.text((x0 + 76, y + 106), "keyingi o'lchovlar boshlanadi", font=font(12), fill=MUTED)

    y = panel(d, (x0, 714, x1, 900), "Minglik va yuqori darajalar", font(18, True))
    star_icon(d, x0 + 44, y + 34, 19, "#FBBF24")
    d.text((x0 + 76, y + 22), "1000 — tashqi uzun chiziq", font=font(13, True), fill=INK)
    d.text((x0 + 76, y + 42), "minglik daraja", font=font(12), fill=MUTED)
    spiral_icon(d, x0 + 44, y + 98, 19, "#60A5FA")
    d.text((x0 + 76, y + 86), "10ⁿ — har daraja yana", font=font(13, True), fill=INK)
    d.text((x0 + 76, y + 106), "bir halqa yoki nur qo'shadi", font=font(12), fill=MUTED)


def draw_right(img, d):
    x0, x1 = 1208, 1560

    y = panel(d, (x0, 214, x1, 490), "YGÖABT asosiy prinsipi", font(18, True))
    items = ["Har bir son — bitta geometrik shaklda",
             "Daraja o'zgarsa — yangi chiziq yoki qatlam",
             "Cheksizlik — cheksiz kengayuvchi struktura",
             "Hisoblash — yagona algoritm asosida",
             "Aniqlik — 100% qaytariluvchi (lossless)"]
    for i, t in enumerate(items):
        yy = y + 22 + i * 40
        check(d, x0 + 26, yy)
        for li, line in enumerate(wrap(d, t, font(13), x1 - x0 - 66)):
            d.text((x0 + 46, yy - 7 + li * 17), line, font=font(13), fill=INK)

    y = panel(d, (x0, 504, x1, 750), "Afzalliklari (o'lchangan)", font(18, True))
    items = [("1 son = 1 belgi", "vizual o'qish, 21 test"),
             ("3.75 bayt / son", "BZT-30, 30 bit"),
             ("2.93x", "matnga nisbatan kichik"),
             ("6.25%", "uint32 ga nisbatan kam")]
    for i, (big, small) in enumerate(items):
        yy = y + 22 + i * 48
        d.text((x0 + 24, yy), "★", font=font(15, True), fill=GOLD)
        d.text((x0 + 46, yy), big, font=font(17, True), fill=CYAN2)
        d.text((x0 + 46 + d.textlength(big, font=font(17, True)) + 10, yy + 3),
               small, font=font(12), fill=MUTED)

    y = panel(d, (x0, 764, x1, 990), "Ilmiy maqsad", font(18, True))
    goals = ["Katta sonlarni ixcham va ko'rinadigan ifodalash",
             "Kvant va kosmologik hisoblar — gipoteza",
             "Superkompyuter arxitekturasi — gipoteza"]
    for i, t in enumerate(goals):
        yy = y + 22 + i * 52
        d.text((x0 + 24, yy), "→", font=font(16, True), fill=GOLD)
        for li, line in enumerate(wrap(d, t, font(13), x1 - x0 - 66)):
            d.text((x0 + 46, yy - 6 + li * 17), line, font=font(13), fill=INK)
    d.text((x0 + 24, 972), "gipotezalar o'lchanmagan — reja: docs/15",
           font=font(11), fill=MUTED)


def mini_glyph(d, cx, cy, r, n):
    digits = []
    v = n
    while v:
        digits.append(v % 10)
        v //= 10
    for k in range(10):
        rr = r * (0.22 + 0.78 * k / 9)
        col = GOLD if k % 2 == 0 else CYAN
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col + (150,), width=1)
    for k, dg in enumerate(digits):
        if dg == 0:
            continue
        a = math.radians(-90 + 36 * dg)
        if k < 10:
            r0 = r * (0.22 + 0.78 * max(0, k - 1) / 9)
            r1 = r * (0.22 + 0.78 * k / 9)
        else:
            r0, r1 = r, r + 8 + 4 * (k - 10)
        d.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                cx + r1 * math.cos(a), cy + r1 * math.sin(a)],
               fill=rgb(PALETTE[k % 10]), width=2)
        d.ellipse([cx + r1 * math.cos(a) - 2, cy + r1 * math.sin(a) - 2,
                   cx + r1 * math.cos(a) + 2, cy + r1 * math.sin(a) + 2],
                  fill=rgb(PALETTE[k % 10]))


def draw_bottom(img, d):
    d.rounded_rectangle([430, 990, 1170, 1042], radius=12, fill=(9, 18, 38, 225),
                        outline=CYAN + (150,), width=1)
    d.text((452, 1016), "Misol:", font=font(14, True), fill=GOLD, anchor="lm")
    d.text((514, 1016), "10 123 456 789  →  d₀=9 … d₁₀=1  →  offset 123 456 789  →  "
                        "30 bit  →  3.75 bayt",
           font=font(14), fill=INK, anchor="lm")
    mini_glyph(d, 1114, 1016, 22, 10_123_456_789)

    d.rounded_rectangle([430, 1054, 1170, 1124], radius=14, fill=(14, 22, 44, 235),
                        outline=GOLD + (210,), width=2)
    d.text((800, 1080), "YGÖABT — son, shakl va hisobning yagona tili.",
           font=font(21, True), fill=GOLD, anchor="mm")
    d.text((800, 1108), "Bekzodjon Teoriyasi · har bir son — o'z geometriyasi bilan",
           font=font(13), fill=MUTED, anchor="mm")

    y = 940
    shapes = [("ring", PALETTE[0]), ("tri", PALETTE[2]), ("hex", PALETTE[1]),
              ("star", PALETTE[3]), ("spiral", PALETTE[6]), ("cube", PALETTE[4])]
    for i, (kind, col) in enumerate(shapes):
        cx = 66 + i * 55
        if kind == "ring":
            ring_icon(d, cx, y, 16, col, 2)
        elif kind == "tri":
            d.polygon([(cx, y - 17), (cx + 16, y + 11), (cx - 16, y + 11)],
                      outline=rgb(col), width=2)
        elif kind == "hex":
            pts = [(cx + 17 * math.cos(math.radians(60 * k - 90)),
                    y + 17 * math.sin(math.radians(60 * k - 90))) for k in range(6)]
            d.polygon(pts, outline=rgb(col), width=2)
        elif kind == "star":
            star_icon(d, cx, y, 17, col)
        elif kind == "spiral":
            spiral_icon(d, cx, y, 16, col)
        else:
            d.rectangle([cx - 13, y - 13, cx + 13, y + 13], outline=rgb(col), width=2)
            d.line([cx - 13, y - 13, cx - 3, y - 3], fill=rgb(col), width=2)
            d.line([cx + 13, y + 13, cx + 3, y + 3], fill=rgb(col), width=2)
    d.text((210, 978), "geometrik alifbo", font=font(11), fill=MUTED, anchor="mm")

    d.rounded_rectangle([1208, 1004, 1560, 1098], radius=14, fill=(9, 18, 38, 225),
                        outline=GOLD + (170,), width=2)
    cx, cy, r = 1258, 1051, 15
    d.arc([cx - 2 * r, cy - r, cx, cy + r], start=0, end=360, fill=CYAN + (255,), width=3)
    d.arc([cx, cy - r, cx + 2 * r, cy + r], start=0, end=360, fill=CYAN + (255,), width=3)
    d.text((1298, 1042), "Cheksizlik endi", font=font(16, True), fill=INK)
    d.text((1298, 1066), "hisoblanadi…", font=font(16, True), fill=GOLD)

    d.line([40, 1150, 1560, 1150], fill=CYAN + (70,), width=1)
    d.text((40, 1174), "✓ isbotlangan · ! gipoteza · o'lchovlar: docs/14, docs/15",
           font=font(12), fill=MUTED, anchor="lm")
    d.text((1560, 1174), "github.com/bekzodjhan/Bekzodjon-Teoriyasi · YGÖABT 1.0",
           font=font(12), fill=MUTED, anchor="rm")


def build(scale: int = 1) -> Image.Image:
    img = background()
    d = ImageDraw.Draw(img, "RGBA")
    draw_center(img, d)
    draw_left(img, d)
    draw_right(img, d)
    draw_top(img, d)
    draw_bottom(img, d)
    d.rectangle([8, 8, W - 9, H - 9], outline=GOLD + (55,), width=2)
    if scale != 1:
        img = img.resize((W * scale, H * scale), Image.LANCZOS)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="img/ygoabt_poster.png")
    ap.add_argument("--scale", type=int, default=1)
    args = ap.parse_args()
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    build(args.scale).save(args.out)
    print("saved", args.out, os.path.getsize(args.out), "bytes")


if __name__ == "__main__":
    main()

"""Render the book to PDF with reportlab (cover, TOC, headers, page numbers)."""

import os

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import B5, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents
from PIL import Image as PILImage

import mdbook

FONT_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
INK = colors.HexColor("#1A1A1A")
MUTED = colors.HexColor("#6B7280")
BRAND = colors.HexColor("#3B3399")
RULE = colors.HexColor("#C9C9D6")
PANEL = colors.HexColor("#F2F2F7")

PAGE_W, PAGE_H = B5
MARGIN_L = MARGIN_R = 19 * mm
MARGIN_T = 22 * mm
MARGIN_B = 20 * mm


def register_fonts():
    family = {
        "Body": "DejaVuSerif.ttf",
        "Body-Bold": "DejaVuSerif-Bold.ttf",
        "Body-Italic": "DejaVuSerif-Italic.ttf",
        "Body-BoldItalic": "DejaVuSerif-BoldItalic.ttf",
        "Head": "DejaVuSans.ttf",
        "Head-Bold": "DejaVuSans-Bold.ttf",
        "Mono": "DejaVuSansMono.ttf",
    }
    for name, file in family.items():
        pdfmetrics.registerFont(TTFont(name, os.path.join(FONT_DIR, file)))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic", boldItalic="Body-BoldItalic")
    pdfmetrics.registerFontFamily("Head", normal="Head", bold="Head-Bold", italic="Head", boldItalic="Head-Bold")


def styles():
    s = {}
    s["body"] = ParagraphStyle(
        "body", fontName="Body", fontSize=9.6, leading=14.4, alignment=TA_JUSTIFY, textColor=INK, spaceAfter=5
    )
    s["chapter"] = ParagraphStyle(
        "chapter", fontName="Head-Bold", fontSize=17, leading=21, textColor=BRAND, spaceBefore=0, spaceAfter=10
    )
    s["front"] = ParagraphStyle(
        "front", fontName="Head-Bold", fontSize=15, leading=19, textColor=BRAND, spaceBefore=0, spaceAfter=8
    )
    s["section"] = ParagraphStyle(
        "section", fontName="Head-Bold", fontSize=12, leading=15.5, textColor=INK, spaceBefore=13, spaceAfter=5
    )
    s["sub"] = ParagraphStyle(
        "sub", fontName="Head-Bold", fontSize=10, leading=13.5, textColor=INK, spaceBefore=10, spaceAfter=3
    )
    s["bullet"] = ParagraphStyle(
        "bullet", parent=s["body"], leftIndent=12, bulletIndent=2, spaceAfter=3, alignment=TA_LEFT
    )
    s["formula"] = ParagraphStyle(
        "formula", fontName="Body-Italic", fontSize=10.2, leading=15, alignment=TA_CENTER, textColor=INK,
        spaceBefore=4, spaceAfter=7,
    )
    s["caption"] = ParagraphStyle(
        "caption", fontName="Body-Italic", fontSize=8.2, leading=11, alignment=TA_CENTER, textColor=MUTED,
        spaceBefore=3, spaceAfter=9,
    )
    s["quote"] = ParagraphStyle(
        "quote", fontName="Body-Italic", fontSize=9.2, leading=13.5, leftIndent=10, rightIndent=6,
        textColor=colors.HexColor("#333344"), spaceBefore=4, spaceAfter=7,
    )
    s["code"] = ParagraphStyle("code", fontName="Mono", fontSize=7.2, leading=9.6, textColor=INK)
    s["table"] = ParagraphStyle("table", fontName="Body", fontSize=7.4, leading=9.6, textColor=INK)
    s["table_head"] = ParagraphStyle("table_head", fontName="Head-Bold", fontSize=7.4, leading=9.6, textColor=INK)
    s["toctitle"] = ParagraphStyle(
        "toctitle", fontName="Head-Bold", fontSize=15, leading=19, textColor=BRAND, spaceAfter=8
    )
    s["toc1"] = ParagraphStyle("toc1", fontName="Head-Bold", fontSize=9, leading=15, textColor=BRAND, spaceBefore=4)
    s["toc2"] = ParagraphStyle("toc2", fontName="Body", fontSize=8.6, leading=12, leftIndent=12, textColor=INK)
    return s


def markup(runs, code_face="Mono"):
    out = []
    for text, style in runs:
        esc = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if style == "b":
            out.append("<b>%s</b>" % esc)
        elif style == "i":
            out.append("<i>%s</i>" % esc)
        elif style == "code":
            out.append('<font face="%s" size="8">%s</font>' % (code_face, esc))
        else:
            out.append(esc)
    return "".join(out)


class FixedTOC(TableOfContents):
    """TOC whose entries come from a previous pass (page numbers stay stable)."""

    def __init__(self, entries=None):
        TableOfContents.__init__(self)
        self._fixed = [tuple(e) + (None,) * (4 - len(e)) for e in (entries or [])]
        self._lastEntries = list(self._fixed)
        self._entries = []

    def beforeBuild(self):
        self._lastEntries = list(self._fixed)
        self._entries = []

    def isSatisfied(self):
        return True

    def notify(self, kind, stuff):
        pass


class BookDoc(BaseDocTemplate):
    def __init__(self, filename, start_with_cover=False, **kw):
        BaseDocTemplate.__init__(self, filename, pagesize=B5, leftMargin=MARGIN_L, rightMargin=MARGIN_R,
                                 topMargin=MARGIN_T, bottomMargin=MARGIN_B, title="BEKZODJON THEORY",
                                 author="Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli", **kw)
        frame = Frame(MARGIN_L, MARGIN_B, PAGE_W - MARGIN_L - MARGIN_R, PAGE_H - MARGIN_T - MARGIN_B, id="body")
        full = Frame(0, 0, PAGE_W, PAGE_H, id="full", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        templates = [
            PageTemplate(id="book", frames=[frame], onPageEnd=self.decorate),
            PageTemplate(id="cover", frames=[full]),
            PageTemplate(id="land", frames=[Frame(0, 0, PAGE_H, PAGE_W, id="land",
                                                  leftPadding=0, rightPadding=0,
                                                  topPadding=0, bottomPadding=0)], onPage=self._land),
        ]
        if start_with_cover:
            by_id = {t.id: t for t in templates}
            templates = [by_id["cover"], by_id["book"], by_id["land"]]
        self.addPageTemplates(templates)
        self.current_chapter = ""
        self.entries = []

    def _land(self, canv, doc):
        canv.setPageSize(landscape(B5))

    def decorate(self, canv, doc):
        if doc.page == 1:
            return
        canv.saveState()
        canv.setFont("Head", 7)
        canv.setFillColor(MUTED)
        canv.drawString(MARGIN_L, PAGE_H - MARGIN_T + 9 * mm, "BEKZODJON THEORY")
        right = self.current_chapter
        if len(right) > 62:
            right = right[:59] + "…"
        canv.drawRightString(PAGE_W - MARGIN_R, PAGE_H - MARGIN_T + 9 * mm, right)
        canv.setStrokeColor(RULE)
        canv.setLineWidth(0.4)
        canv.line(MARGIN_L, PAGE_H - MARGIN_T + 6.5 * mm, PAGE_W - MARGIN_R, PAGE_H - MARGIN_T + 6.5 * mm)
        canv.setFont("Body", 8)
        canv.setFillColor(MUTED)
        canv.drawCentredString(PAGE_W / 2, MARGIN_B - 9 * mm, str(doc.page - 1))
        canv.restoreState()

    def afterFlowable(self, flowable):
        if not isinstance(flowable, Paragraph):
            return
        if flowable.style.name in ("chapter", "front"):
            text = flowable.getPlainText()
            self.current_chapter = text
            self.entries.append((0, text, self.page - 1))
            key = "ch%d" % len(self.entries)
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=0, closed=False)


def figure_flowable(path, caption, st):
    with PILImage.open(path) as im:
        w, h = im.size
    base = os.path.basename(path)
    if base.startswith("wide_"):
        max_w = PAGE_H - 16 * mm
        scale = min(max_w / w, (PAGE_W - 16 * mm) / h, 1.0)
        img = Image(path, width=w * scale, height=h * scale)
        img.hAlign = "CENTER"
        return [NextPageTemplate("land"), PageBreak(), Spacer(1, 4 * mm), img,
                NextPageTemplate("book"), PageBreak()]
    max_w = PAGE_W - MARGIN_L - MARGIN_R
    full = base.startswith("full_")
    max_h = (PAGE_H - MARGIN_T - MARGIN_B - 12 * mm) if full else 105 * mm
    scale = min(max_w / w, max_h / h, 1.0)
    img = Image(path, width=w * scale, height=h * scale)
    img.hAlign = "CENTER"
    block = KeepTogether([img, Paragraph(caption, st["caption"])])
    if full:
        return [PageBreak(), block, PageBreak()]
    return [block]


def table_flowable(rows, st):
    ncols = max(len(r) for r in rows)
    rows = [r + [""] * (ncols - len(r)) for r in rows]
    widths = [max(7, min(30, max(len(c) for c in col))) for col in zip(*rows)]
    total = sum(widths)
    avail = PAGE_W - MARGIN_L - MARGIN_R
    col_widths = [avail * w / total for w in widths]
    data = []
    for r, row in enumerate(rows):
        style = st["table_head"] if r == 0 else st["table"]
        data.append([Paragraph(markup(mdbook.inline_runs(cell)), style) for cell in row])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), PANEL),
                ("GRID", (0, 0), (-1, -1), 0.35, RULE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ]
        )
    )
    return [Spacer(1, 3), t, Spacer(1, 8)]


def code_flowable(text, st):
    pre = Preformatted(text, st["code"], maxLineLength=110)
    t = Table([[pre]], colWidths=[PAGE_W - MARGIN_L - MARGIN_R])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PANEL),
                ("BOX", (0, 0), (-1, -1), 0.35, RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return [Spacer(1, 3), t, Spacer(1, 8)]


def _story(blocks, st, cover_path, toc_entries, toc_page):
    story = []
    has_cover = bool(cover_path and os.path.exists(cover_path))
    if has_cover:
        story.append(NextPageTemplate("cover"))
        story.append(Image(cover_path, width=PAGE_W, height=PAGE_H))
        story.append(NextPageTemplate("book"))
        story.append(PageBreak())

    if toc_page:
        toc = FixedTOC(toc_entries)
        toc.levelStyles = [st["toc1"]]
        toc.dotsMinLevel = 0
        story.append(Paragraph("Mundarija", st["toctitle"]))
        story.append(Spacer(1, 6))
        story.append(toc)
        story.append(PageBreak())

    last_break = bool(story)
    for b in blocks:
        t = b["t"]
        if t in ("chapter", "front"):
            if not last_break:
                story.append(PageBreak())
            story.append(Paragraph(markup([(b["text"], "")]), st["chapter" if t == "chapter" else "front"]))
            last_break = False
            continue
        last_break = False
        if t == "section":
            story.append(Paragraph(markup([(b["text"], "")]), st["section"]))
        elif t == "sub":
            story.append(Paragraph(markup([(b["text"], "")]), st["sub"]))
        elif t == "p":
            story.append(Paragraph(markup(b["runs"]), st["body"]))
        elif t == "quote":
            story.append(Paragraph(markup(b["runs"]), st["quote"]))
        elif t == "formula":
            story.append(Paragraph(markup([(b["text"], "")]), st["formula"]))
        elif t == "ul":
            items = [Paragraph(markup(item), st["bullet"], bulletText="•") for item in b["items"]]
            story.append(KeepTogether(items) if len(items) <= 8 else items[0])
            if len(items) > 8:
                story.extend(items[1:])
        elif t == "ol":
            items = [Paragraph(markup(item), st["bullet"], bulletText="%d." % n)
                     for n, item in enumerate(b["items"], 1)]
            story.append(KeepTogether(items) if len(items) <= 8 else items[0])
            if len(items) > 8:
                story.extend(items[1:])
        elif t == "table":
            story.extend(table_flowable(b["rows"], st))
        elif t == "code":
            story.extend(code_flowable(b["text"], st))
        elif t == "fig":
            story.extend(figure_flowable(b["path"], b["caption"], st))
    return story


def build(blocks, out_path, cover_path=None, toc_page=True):
    register_fonts()
    st = styles()
    has_cover = bool(cover_path and os.path.exists(cover_path))
    entries = []
    for _attempt in range(4):
        doc = BookDoc(out_path, start_with_cover=has_cover)
        doc.build(_story(blocks, st, cover_path, entries, toc_page))
        if not toc_page or doc.entries == entries:
            break
        entries = doc.entries
    return out_path

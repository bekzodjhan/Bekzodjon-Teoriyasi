"""Render the book to DOCX with python-docx (editable manuscript)."""

import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image as PILImage

import mdbook

BRAND = RGBColor(0x3B, 0x33, 0x99)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x6B, 0x72, 0x80)
BODY_FONT = "DejaVu Serif"
HEAD_FONT = "DejaVu Sans"
MONO_FONT = "DejaVu Sans Mono"


def _shade(paragraph, hex_color="F2F2F7"):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    pPr.append(shd)


def _field(paragraph, instr):
    run = paragraph.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instr)
    run._r.addnext(fld)


def add_page_numbers(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)
    for r in p.runs:
        r.font.name = BODY_FONT
        r.font.size = Pt(8)
        r.font.color.rgb = MUTED


def add_toc(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), r'TOC \o "1-3" \h \z \u')
    placeholder = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "Mundarija: Word dasturida Ctrl+A, F9 tugmalarini bosing (sahifa raqamlari yangilanadi)."
    placeholder.append(t)
    fld.append(placeholder)
    run._r.addnext(fld)


def style_document(doc):
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for name, size, color in (("Heading 1", 19, BRAND), ("Heading 2", 13, INK), ("Heading 3", 11, INK)):
        st = doc.styles[name]
        st.font.name = HEAD_FONT
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(12)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT


def add_runs(paragraph, runs, mono_size=9):
    for text, style in runs:
        run = paragraph.add_run(text)
        if style == "b":
            run.bold = True
        elif style == "i":
            run.italic = True
        elif style == "code":
            run.font.name = MONO_FONT
            run.font.size = Pt(mono_size)
    return paragraph


def add_table(doc, rows):
    ncols = max(len(r) for r in rows)
    rows = [r + [""] * (ncols - len(r)) for r in rows]
    table = doc.add_table(rows=0, cols=ncols)
    table.style = "Table Grid"
    for i, row in enumerate(rows):
        cells = table.add_row().cells
        for j, value in enumerate(row):
            cells[j].text = ""
            p = cells[j].paragraphs[0]
            for text, style in mdbook.inline_runs(value):
                run = p.add_run(text)
                run.font.size = Pt(8)
                run.font.name = MONO_FONT if style == "code" else (HEAD_FONT if i == 0 else BODY_FONT)
                run.bold = (i == 0) or style == "b"
                run.italic = style == "i"
            if i == 0:
                _shade(p, "EDEDF5")
            p.paragraph_format.space_after = Pt(0)
    doc.add_paragraph()


def add_code(doc, text):
    for line in text.split("\n"):
        p = doc.add_paragraph()
        run = p.add_run(line if line else " ")
        run.font.name = MONO_FONT
        run.font.size = Pt(8)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _shade(p)
    doc.add_paragraph()


def add_figure(doc, path, caption):
    with PILImage.open(path) as im:
        w, h = im.size
    max_w = Cm(15.5)
    doc.add_picture(path, width=max_w if w / h >= 1.2 else max_w * 0.75)
    pic_par = doc.paragraphs[-1]
    pic_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph()
    run = cap.add_run(caption)
    run.italic = True
    run.font.size = Pt(8.5)
    run.font.color.rgb = MUTED
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER


def build(blocks, out_path, cover_path):
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(17.6)
    section.page_height = Cm(25.0)
    section.left_margin = section.right_margin = Cm(2.0)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    style_document(doc)
    add_page_numbers(section)

    if cover_path and os.path.exists(cover_path):
        doc.add_picture(cover_path, width=Cm(17.6))
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    title = doc.add_paragraph()
    run = title.add_run("Mundarija")
    run.bold = True
    run.font.name = HEAD_FONT
    run.font.size = Pt(16)
    run.font.color.rgb = BRAND
    add_toc(doc)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    first = True
    for b in blocks:
        t = b["t"]
        if t in ("chapter", "front"):
            if not first:
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            first = False
            p = doc.add_heading(b["text"], level=1)
            if t == "front":
                p.runs[0].font.size = Pt(16)
        elif t == "section":
            doc.add_heading(b["text"], level=2)
        elif t == "sub":
            doc.add_heading(b["text"], level=3)
        elif t == "p":
            add_runs(doc.add_paragraph(), b["runs"])
        elif t == "quote":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            add_runs(p, b["runs"])
            for r in p.runs:
                r.italic = True
        elif t == "formula":
            p = doc.add_paragraph()
            run = p.add_run(b["text"])
            run.italic = True
            run.font.name = BODY_FONT
            run.font.size = Pt(11)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif t == "ul":
            for item in b["items"]:
                add_runs(doc.add_paragraph(style="List Bullet"), item)
        elif t == "ol":
            for item in b["items"]:
                add_runs(doc.add_paragraph(style="List Number"), item)
        elif t == "table":
            add_table(doc, b["rows"])
        elif t == "code":
            add_code(doc, b["text"])
        elif t == "fig":
            add_figure(doc, b["path"], b["caption"])

    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)

    doc.save(out_path)
    return out_path

"""Build the nucleus-ring book (BZT-R)."""

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_docx
import build_pdf
import mdbook

CHAPTERS = os.path.join(ROOT, "book3", "chapters")
FIGURES = os.path.join(ROOT, "figures")
OUT = os.path.join(ROOT, "out")
NAME = "BEKZODJON_THEORY_YADRO"


def main():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    blocks = mdbook.load_book(CHAPTERS, FIGURES)
    info = mdbook.stats(blocks)

    pdf_path = os.path.join(OUT, NAME + ".pdf")
    docx_path = os.path.join(OUT, NAME + ".docx")
    cover = os.path.join(FIGURES, "fig_r0_cover.png")

    build_pdf.build(blocks, pdf_path, cover)
    build_docx.build(blocks, docx_path, cover)

    info["pdf_bytes"] = os.path.getsize(pdf_path)
    info["docx_bytes"] = os.path.getsize(docx_path)
    info["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "book3_stats.json"), "w") as f:
        json.dump(info, f, indent=2)
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()

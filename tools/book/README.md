# Book typesetting scripts

`book.py` and `book3.py` are the reportlab scripts that produced the 2nd and 3rd editions of the
book (cover, running headers, tables, page numbering). They are kept for transparency: the PDFs
in `v2-yadro-halqa/book/` and `v6-kitob/kitob/` were typeset with them.

They are **not** reproducible from this repository alone — they read `results.json`, `bench.txt`
and an external emblem image, and expect reportlab with the DejaVu fonts installed.

```bash
pip install reportlab pillow
python3 book.py     # writes the 3rd-edition PDF next to the script
```

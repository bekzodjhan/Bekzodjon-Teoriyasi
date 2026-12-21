"""Tiny Markdown subset parser shared by the PDF and DOCX builders.

Supported: # chapters, ## sections, ### subsections, paragraphs, bullet and
numbered lists, pipe tables, fenced code, $$ formulas, [[FIG:file|caption]],
> quotes.  Everything else is passed through as text.
"""

import os
import re

SUP_MAP = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '+': '⁺', '-': '⁻', '−': '⁻', '(': '⁽', ')': '⁾', 'n': 'ⁿ', 'i': 'ⁱ', 'a': 'ᵃ', 'b': 'ᵇ', 'c': 'ᶜ', 'd': 'ᵈ', 'e': 'ᵉ', 'f': 'ᶠ', 'g': 'ᵍ', 'h': 'ʰ', 'j': 'ʲ', 'k': 'ᵏ', 'l': 'ˡ', 'm': 'ᵐ', 'o': 'ᵒ', 'p': 'ᵖ', 'r': 'ʳ', 's': 'ˢ', 't': 'ᵗ', 'u': 'ᵘ', 'v': 'ᵛ', 'w': 'ʷ', 'x': 'ˣ', 'y': 'ʸ', 'z': 'ᶻ'}
SUB_MAP = {'0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄', '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉', '+': '₊', '-': '₋', '−': '₋', '(': '₍', ')': '₎', 'i': 'ᵢ', 'j': 'ⱼ', 'k': 'ₖ', 'm': 'ₘ', 'n': 'ₙ', 't': 'ₜ', 'x': 'ₓ', 'a': 'ₐ', 'e': 'ₑ', 'o': 'ₒ', 'p': 'ₚ', 's': 'ₛ', 'u': 'ᵤ', 'v': 'ᵥ'}


def _convert(expr, table):
    out = []
    for ch in expr:
        if ch not in table:
            return None
        out.append(table[ch])
    return "".join(out)


def pretty_math(text):
    """Turn 12^{{k-1}} / log_2 into Unicode superscripts/subscripts where possible."""
    def braced(m):
        expr, table, mark = m.group(2), (SUP_MAP if m.group(1) == "^" else SUB_MAP), m.group(1)
        conv = _convert(expr, table)
        return conv if conv else "%s(%s)" % (mark, expr)

    text = re.sub(r"([\^_])\{([^}]*)\}", braced, text)

    def single(m):
        conv = _convert(m.group(2), SUP_MAP if m.group(1) == "^" else SUB_MAP)
        return conv if conv else m.group(0)

    return re.sub(r"([\^_])([0-9A-Za-z])", single, text)


FIG_RE = re.compile(r"\[\[FIG:([^|\]]+)\|([^\]]+)\]\]")
INLINE_RE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def inline_runs(text):
    """Split a line into (text, style) runs: style in {'', 'b', 'i', 'code'}."""
    runs = []
    for part in INLINE_RE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            runs.append((pretty_math(part[2:-2]), "b"))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            runs.append((pretty_math(part[1:-1]), "i"))
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            runs.append((part[1:-1], "code"))
        else:
            runs.append((pretty_math(part), ""))
    return runs


def _split_row(line):
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return cells


def _is_separator(line):
    s = line.strip()
    return bool(s) and set(s.replace("|", "").strip()) <= {"-", ":", " "} and "-" in s


def parse_file(path, figures_dir):
    blocks = []
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        if stripped.startswith("### "):
            blocks.append({"t": "sub", "text": stripped[4:].strip()})
            i += 1
            continue
        if stripped.startswith("## "):
            blocks.append({"t": "section", "text": stripped[3:].strip()})
            i += 1
            continue
        if stripped.startswith("#! "):
            blocks.append({"t": "front", "text": stripped[3:].strip()})
            i += 1
            continue
        if stripped.startswith("# "):
            blocks.append({"t": "chapter", "text": stripped[2:].strip()})
            i += 1
            continue

        if stripped.startswith("```"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            blocks.append({"t": "code", "text": "\n".join(buf)})
            continue

        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            blocks.append({"t": "formula", "text": pretty_math(stripped[2:-2].strip())})
            i += 1
            continue

        m = FIG_RE.match(stripped)
        if m:
            blocks.append({"t": "fig", "path": os.path.join(figures_dir, m.group(1)), "caption": m.group(2)})
            i += 1
            continue

        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            blocks.append({"t": "quote", "runs": inline_runs(" ".join(buf))})
            continue

        if stripped.startswith("|") and i + 1 < n and _is_separator(lines[i + 1]):
            rows = [_split_row(stripped)]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                rows.append(_split_row(lines[i]))
                i += 1
            blocks.append({"t": "table", "rows": rows})
            continue

        if stripped.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- "):
                items.append(inline_runs(lines[i].strip()[2:].strip()))
                i += 1
            blocks.append({"t": "ul", "items": items})
            continue

        if re.match(r"^\d+\.\s", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s", lines[i].strip()):
                items.append(inline_runs(re.sub(r"^\d+\.\s", "", lines[i].strip())))
                i += 1
            blocks.append({"t": "ol", "items": items})
            continue

        # plain paragraph: join consecutive non-empty, non-special lines
        buf = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("#", "|", "```", "$$", ">", "- ", "[[")) or re.match(r"^\d+\.\s", nxt) or nxt == "---":
                break
            buf.append(nxt)
            i += 1
        blocks.append({"t": "p", "runs": inline_runs(" ".join(buf))})
    return blocks


def load_book(chapter_dir, figures_dir):
    names = sorted(f for f in os.listdir(chapter_dir) if f.endswith(".md"))
    blocks = []
    for name in names:
        blocks.extend(parse_file(os.path.join(chapter_dir, name), figures_dir))
    return blocks


def stats(blocks):
    words = 0
    tables = 0
    figs = 0
    code = 0
    chapters = 0
    for b in blocks:
        if b["t"] in ("p", "quote"):
            words += sum(len(r[0].split()) for r in b["runs"])
        elif b["t"] in ("ul", "ol"):
            for item in b["items"]:
                words += sum(len(r[0].split()) for r in item)
        elif b["t"] == "table":
            tables += 1
            for row in b["rows"]:
                words += sum(len(c.split()) for c in row)
        elif b["t"] == "fig":
            figs += 1
        elif b["t"] == "code":
            code += 1
        elif b["t"] == "chapter":
            chapters += 1
    return {"words": words, "tables": tables, "figures": figs, "code_blocks": code, "chapters": chapters, "blocks": len(blocks)}

import pathlib

OKINA = chr(0x02BB)
p = pathlib.Path(__file__).with_name("make_dial_figures.py")
s = p.read_text(encoding="utf-8")

pairs = [
    (r"qo\u02bshadi", "qo" + OKINA + "shadi"),
    (r"qo\u02bshiladi", "qo" + OKINA + "shiladi"),
    (r"\u02b", OKINA),
    (r"o\u02bzi", "o" + OKINA + "zi"),
    (r"bo\u02bbladi", "bo" + OKINA + "ladi"),
    (r"bo\u02bblsa", "bo" + OKINA + "lsa"),
    (r"yo\u02bq", "yo" + OKINA + "q"),
    (r"to\u02bblganda", "to" + OKINA + "lganda"),
    (r"to\u02bbliq", "to" + OKINA + "liq"),
    (r"o\u02bbqiladi", "o" + OKINA + "qiladi"),
    (r"O\u02bbQILADI", "O" + OKINA + "QILADI"),
    (r"\u02bb", OKINA),
]
for bad, good in pairs:
    s = s.replace(bad, good)
p.write_text(s, encoding="utf-8")
print("ok", s.count(OKINA))

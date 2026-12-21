"""YGÖABT hisob-kitob kalkulyatori.

    python3 hisob.py 10123456789          # bitta son
    python3 hisob.py 10123456789 --csv t.csv
    python3 hisob.py --batch              # hajm jadvali (1e3 … 1e9)
"""
from __future__ import annotations

import argparse
import csv

import ygoabt as y

BASE = 10_000_000_000


def fmt(n: int) -> str:
    s = str(n)
    out = []
    while len(s) > 3:
        out.append(s[-3:])
        s = s[:-3]
    out.append(s)
    return " ".join(reversed(out))


def table(n: int, out_csv: str | None = None):
    sp = y.spec(n)
    print(f"SON: {fmt(n)}  ({len(str(n))} xona)\n")
    print(f"{'daraja':<8}{'raqam':>6}{'burchak':>10}{'radius':>9}  shakl")
    rows = []
    for m in sp.marks:
        shape = "halqa" if m.kind == "ring" else f"nur (L={m.outer - m.inner:.0f})"
        print(f"10^{m.order:<5}{m.digit:>6}{m.angle:>9.0f}°{m.outer:>9.0f}  {shape}")
        rows.append([m.order, m.digit, round(m.angle), round(m.outer), m.kind])

    print(f"\nbelgi: {len(sp.rings())} halqa + {len(sp.rays())} nur")
    print(f"bitlar: {len(sp.marks)} x 30 = {len(sp.marks) * 30} bit "
          f"({len(sp.marks) * 30 / 8:.2f} bayt)")
    text = len(str(n))
    print(f"matn: {text} bayt")

    if BASE <= n < BASE + 2**30:
        k = n - BASE
        print(f"BZT-30: offset {fmt(k)} -> 30 bit "
              f"(bitta son 4 bayt, oqimda 3.75 bayt/son)")
    else:
        print("BZT-30: son 10^10 … 10.999e9 oralig'ida emas — offset qo'llanmaydi")
    print("\nQo'lda tekshiruv: burchak = -90 + 36*raqam;  radius = 70 + 30*daraja")

    if out_csv:
        with open(out_csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["daraja", "raqam", "burchak_gradus", "radius", "shakl"])
            w.writerows(rows)
        print(f"CSV: {out_csv} (Excel/LibreOffice uchun)")


def batch():
    print(f"{'sonlar':>14}{'matn (11 B)':>16}{'BZT-30 (3.75 B)':>18}{'tejash':>10}")
    for e in (3, 4, 5, 6, 7, 8, 9):
        n = 10 ** e
        text = n * 11
        bzt = n * 3.75
        def human(b):
            for unit in ("B", "KB", "MB", "GB", "TB"):
                if b < 1000:
                    return f"{b:.2f} {unit}"
                b /= 1000
            return f"{b:.2f} PB"
        print(f"{n:>14}{human(text):>16}{human(bzt):>18}{'2.93x':>10}")
    print("\nteja = matn / BZT-30 = 11 / 3.75 = 2.93x")
    print("uint32 ga nisbatan: 4 / 3.75 = 1.067x (6.25% kam)")
    print("Eslatma: bu faqat hajm; tezlik docs/14 va docs/15 da.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("number", nargs="?", type=int)
    ap.add_argument("--csv")
    ap.add_argument("--batch", action="store_true")
    a = ap.parse_args()
    if a.batch:
        batch()
        return 0
    if a.number is None:
        ap.print_help()
        return 1
    table(a.number, a.csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# BZT-R — Yadro va halqalar

**Bekzodjon nazariyasining 2-nashri: son = yadro + halqa.**
Muallif: **Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli** · Toshkent, 2026

> Markazda **0** — yadro. Atrofida halqalar: **0.99 → 0.999 → 0.9999**.
> Har yangi xona — yangi halqa. Son **1** ga yetsa, **1 ning oʻzi yangi yadro** boʻladi.
> Cheksizlik yoʻq — faqat halqa qoʻshiladi.

Bu nashrda shakllar alifbosi va «12» lik tizim **butunlay olib tashlandi**. Qolgan yagona gʻoya —
yadro, halqalar va 0 dan 1 gacha boʻlgan aniqlik.

## Natijalar (oʻlchangan)

| Sinov | Natija |
|---|---|
| Chegara yaqinida aniqlik (turgʻun nuqtaga nisbatan) | **21×** (halqa 1) … **9.4 mln×** (halqa 8) |
| 1 − 10⁻⁷ hisobi | float32 xatosi **19 %** → BZT-R **≤ 0.00003 %** |
| Bit/son (1 − 10⁻⁸ aniqligida) | turgʻun **27 bit** → BZT-R **13 bit** |
| Chegara maʼlumoti (entropiya) | **18.8 bit** vs 27.0 bit → **1.44×** |
| Softmax chiqishi (AI) | **20.5 bit** vs 27.0 bit → **1.32×** |
| Kod/jadval hajmi | 17 941 → **6 125 bayt** |
| Tartiblash | 20 000 sonda **0 buzilish**, `nan` yoʻq |
| Tezlik (Python) | encode ≈ 1.1 mln/s, decode ≈ 3.3 mln/s |

Besh mezon boʻyicha boshqa tizimlar bilan solishtirish: **22/25 ball** (float32 — 13, posit — 17).
Batafsil: [`docs/PRIOR_ART.md`](docs/PRIOR_ART.md).

## Kitob va plakat

| Fayl | Nima |
|---|---|
| [`book/BEKZODJON_THEORY_YADRO.pdf`](book/BEKZODJON_THEORY_YADRO.pdf) | asosiy kitob, 49 sahifa, 17 rasm, 9 bob |
| [`book/BZT_POSTER_A3.pdf`](book/BZT_POSTER_A3.pdf) | A3 plakat (bosmaga tayyor) |
| [`images/poster.png`](images/poster.png) | plakat, PNG |
| [`images/siferblat.png`](images/siferblat.png) | siferblat sahifasi |

## Tuzilma

```
v2-yadro-halqa/
├── book/        kitob (PDF) va plakat
├── chapters/    kitob matni (markdown, 10 fayl)
├── bzt3/        yadro-halqa kodi: ring.py, bench.py
├── bzt2/        4 bitli kvantlash + entropiya (siqish quvuri)
├── tests/       testlar (bir qiymatlilik, chegara, tartib, oʻtish)
├── figures/     barcha rasmlarni chizuvchi skriptlar
├── build/       kitobni PDF/DOCX ga yigʻuvchi skriptlar
└── docs/        natijalar va oldingi ishlar (prior art)
```

## Ishga tushirish

```bash
python3 -m bzt3.bench                      # barcha oʻlchovlar
python3 -m unittest discover -s tests -t . # testlar
python3 build/build_book3.py               # kitobni qayta yigʻish (PDF + DOCX)
python3 figures/make_chapter_figures.py    # rasmlarni qayta chizish
```

Kod sof Python — tashqi kutubxona kerak emas (rasmlar uchun `matplotlib`, kitob uchun `reportlab`).

## Qisqa misol

```python
from bzt3 import ring

ring.encode(0.9997, p=6)      # (0, 1, 3, 3000000)  -> yadro 0, halqa 3
ring.decode((0, 1, 3, 3000000))  # 0.9997
ring.to_string((0, 1, 3, 3000000))  # '0.9997'
ring.max_abs_error(0, 3, p=6)  # 5e-11 — xato oldindan maʼlum
```

## Oldingi ishlar (halol)

«Chegara yaqinida aniqlikni oshirish» gʻoyasi yangi emas:

- **Level-index arithmetic** — Clenshaw & Olver, 1984
- **Posit / unum** — J. Gustafson, 2015
- **Decimal floating point** — IEEE 754-2008
- **Interval arithmetika** — 1960-yillardan

BZT-R ning oʻziga xosligi: **4 maydonli kod** (yadro, rejim, halqa, mantissa), **«1 — yangi yadro» qoidasi**,
**halqa raqami = xato koʻrsatkichi**, va **yetakchi 9 larni 4 bit bilan yozish** tricki.
Batafsil: [`docs/PRIOR_ART.md`](docs/PRIOR_ART.md).

## Iqtibos

```bibtex
@book{xudoyberdiyev2026bzt,
  author = {Xudoyberdiyev, Bekzodjon Xamroqul o'g'li},
  title  = {Bekzodjon Theory: Yadro va halqalar (BZT-R)},
  year   = {2026},
  note   = {github.com/bekzodjhan/Bekzodjon-Teoriyasi}
}
```

## Litsenziya

Matn va rasmlar — **CC BY 4.0**; kod — **MIT**.

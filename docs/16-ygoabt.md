# 16 · YGÖABT — Yagona Geometrik Ölchov belgisi

**YGÖABT** = **Y**agona **G**eometrik **Ö**lchov **A**lgebra **A**lifmetika
**A**lgoritm **A**stronomiya **AI** **A**vtomatik **B**ekzodjon **T**eoriyasi.

![YGÖABT poster](../glyph/img/ygoabt_poster.png)

**1 YGÖABT = 1 son = 1 to'liq geometrik belgi.**
Son qanchalik katta bo'lsa, belgi shunchalik ko'p "daraja" qo'shadi —
har bir yangi daraja belgiga **bitta aniq o'zgarish** kiritadi.

![YGÖABT belgisi](../glyph/img/ygoabt_10123456789.png)

## 0. Poster — yagona ko'rinish

![Poster](../glyph/img/ygoabt_poster.png)

Poster to'rt qismdan iborat:

| Qism | Nima ko'rsatadi |
|---|---|
| Markaz | 10 halqa, 0…9 burchak shkalasi, quyosh nurlari, BZT yadrosi |
| Chap ustun | ichki darajalar (10…100), 100+ nurlar, 1000+ uzun chiziqlar |
| O'ng ustun | asosiy prinsip, **o'lchangan** afzalliklar, ilmiy maqsad |
| Past | hisob-kitob misoli, ramzlar, shior |

Da'volar belgilangan: **✓ isbotlangan** (matematik/o'lchov) va
**! gipoteza** (hali o'lchanmagan). Poster `glyph/poster.py` bilan
qayta chiziladi:

```bash
cd glyph && python3 poster.py --out img/ygoabt_poster.png
```

## 1. Qoida: radius = daraja, burchak = raqam

```
N = Σ d_k · 10^k

k = 0 … 9   → halqa k,  burchak θ = −90° + 36° · d_k
k ≥ 10      → nur j = k−10, burchak θ = −90° + 36° · d_k,
              uzunlik L_j = 26 + 16·j
```

- **Burchak** raqamni bildiradi: 0 → 12 soat, 1 → 36° o'ngga, … 9 → 324°.
  Soat kabi, lekin 10 pozitsiya.
- **Radius** o'nlik darajani bildiradi: ichkaridan tashqariga
  `10⁰, 10¹, …, 10⁹`.
- **10 halqa × 10 pozitsiya = 100 katak** — belgi ichidagi to'liq shkala.
- **100 katakdan keyin** (ya'ni `10¹⁰` va undan yuqori) **quyosh nurlari**
  boshlanadi: har bir yangi daraja — bitta nur, uzunligi o'sadi.

## 2. Har bir daraja — bitta o'zgarish

| Daraja | Halqa | Rang | Naqsh | Belgilar soni |
|---|---|---|---|---|
| 10⁰ | 1 | binafsha | qattiq | 1 |
| 10¹ | 2 | moviy | uzuq | 2 |
| 10² | 3 | yashil | nuqta | 3 |
| 10³ | 4 | sariq | uzun-uzuq | 4 |
| 10⁴ | 5 | pushti | kalta-uzuq | 5 |
| 10⁵ | 6 | nilufar | aralash | 6 |
| 10⁶ | 7 | ko'k | zich-nuqta | 7 |
| 10⁷ | 8 | och-pushti | juft | 8 |
| 10⁸ | 9 | yashil-och | uchlik | 9 |
| 10⁹ | 10 | to'q sariq | besh | 10 |

Ya'ni daraja o'zgarsa: **radius +30 px, yangi rang, yangi naqsh, +1 belgi**.
To'rt o'zgarish birga — belgi bir qarashda "qaysi daraja" ekanini aytadi.

![Darajalar shkalasi](../glyph/img/ygoabt_legend.png)

## 3. 100 katakdan keyin — quyosh nurlari

| Daraja | Shakl |
|---|---|
| 10¹⁰ | birinchi nur, uzunlik 26 |
| 10¹¹ | ikkinchi nur, uzunlik 42 |
| 10¹² | uchinchi nur, uzunlik 58 |
| … | har biri 16 px uzunroq |

Nur ham burchak bilan raqamni bildiradi: `d_k = 0` → nur yo'q.
Shu tariqa **sonlar cheksiz**: har yangi daraja bitta nur qo'shadi.

## 4. Matematik ta'rif

```
Belgi G(N) = { (k, d_k, θ_k, r_k) : k = 0 … K }

θ_k = −90° + 36°·d_k          (burchak, raqam)
r_k = 70 + 30·k  (k ≤ 9)      (radius, daraja)
L_j = 26 + 16·j  (j = k−10)   (nur uzunligi)

Qaytarish:  N = Σ d_k · 10^k
```

**Invertivlik.** Har bir `k` uchun bitta va faqat bitta belgi bor
(halqa yoki nur). `d_k = 0` bo'lsa — belgi yo'q (bo'sh katak).
Shuning uchun `G` in'ektiv: `G(N₁) = G(N₂) ⇒ N₁ = N₂`.
Testlar: 0…999, `10⁰…10¹⁹`, 300 ta tasodifiy son — barchasi qaytdi.

## 5. Misollar

| Son | Belgi | Izoh |
|---|---|---|
| 0 | ![0](../glyph/img/ygoabt_0.png) | hamma halqa bo'sh |
| 7 | ![7](../glyph/img/ygoabt_7.png) | bitta qo'l, 10⁰ da |
| 42 | ![42](../glyph/img/ygoabt_42.png) | 2 qo'l: 10⁰=2, 10¹=4 |
| 2026 | ![2026](../glyph/img/ygoabt_2026.png) | 4 halqa ishlaydi |
| 10 123 456 789 | ![10mlrd](../glyph/img/ygoabt_10123456789.png) | 10 halqa + 1 nur |
| 10¹⁵+1 | ![10^15](../glyph/img/ygoabt_1000000000000001.png) | 6 nur |

## 6. Yaxlit sxema: YGÖABT ↔ Bekzodjon Teoriyasi

![Sxema](../glyph/img/ygoabt_scheme.png)

```
Son N ──► YGÖABT belgisi ──► BZT-30 (offset + 30 bit) ──► saqlash
   ▲                                                          │
   └──────────────── o'qish (decode) ─────────────────────────┘
```

- **YGÖABT** — ko'zga ko'rinadigan qatlam: son → geometriya.
- **BZT-30** — bit qatlami: 11 xonali son → offset → 30 bit → 3.75 bayt.
- Ikkisi bir xil sonni ikki xil ko'rinishda beradi: **inson** belgini
  o'qiydi, **mashina** bitni o'qiydi. Ikkisi ham qaytariluvchan.

### BZT-30 bilan bog'lanish

| Son | Halqa + nur | Offset | Bayt |
|---|---|---|---|
| 10 000 000 000 | 10 + 1 | 0 | 4 |
| 10 123 456 789 | 10 + 1 | 123 456 789 | 4 |
| 10 999 999 999 | 10 + 1 | 999 999 999 | 4 |

1000 ta son: **3750 bayt = 3.75 bayt/son** (matn: 11 bayt/son, **2.93x**).

## 7. Kod

```python
import ygoabt as y

sp = y.spec(10_123_456_789)      # geometrik tavsif
y.to_number(sp)                  # -> 10123456789
y.spec_text(sp)                  # "N=...;R0=9;R1=8;...;Y10=1"
y.parse_text(y.spec_text(sp))    # teskari

y.render_svg(sp, "a.svg")
y.render_png(sp, "a.png")
y.render_legend("img")
y.render_scheme("img")
```

```bash
cd glyph
python3 ygoabt.py --numbers 0,7,42,2026,10123456789,1000000000000001
python3 demo_bzt.py          # YGÖABT + BZT-30 birgalikda
python3 -m pytest -q         # 21 test
```

## 8. Nega bu foydali

1. **Bir qarashda daraja.** Sonning kattaligi — belgining radiusi;
   raqamlar — burchaklar. 11 xonali sonni o'qish uchun 11 raqam emas,
   bitta shakl yetadi.
2. **Har daraja — bitta o'zgarish.** Rang/naqsh/belgi soni darajani
   takrorlaydi: bitta elementni o'qish xato qilsa, qolganlari tuzatadi
   (redundantlik).
3. **Cheksiz kengayish.** 100 katakdan keyin nurlar qo'shiladi — son
   qanchalik katta bo'lsa, shakl shunchalik "quyosh"ga aylanadi.
4. **Mashina bilan birlik.** Xuddi shu son BZT-30 da 3.75 bayt;
   belgi esa inson uchun. Ikki qatlam bir-birini tekshiradi.

## 9. Halol cheklov

- Bu — **vizualizatsiya va yozuv tizimi**, siqish algoritmi emas.
  Belgi o'zi bayt tejash bermaydi; hajmni BZT-30 beradi.
- Kompyuter belgini **spec** (halqa/burchak) orqali o'qiydi. Rastr
  rasmdan (PNG) avtomatik o'qish — alohida OCR masalasi, bu paketda yo'q.
- 10 dan katta darajalar uchun kanvas chegarasi bor: `10²⁰` dan keyin
  nurlar uzunlashadi va rasm kattalashtirilishi kerak.
- Ranglar — brend palitrasi; rang ko'rligi uchun naqsh va belgi soni
  ham darajani bildiradi (faqat rangga tayanmaydi).

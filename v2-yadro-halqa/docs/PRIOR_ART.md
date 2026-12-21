# Oldingi ishlar (prior art) va taqqoslash

Bu hujjat ochiq yozilgan: BZT-R **butunlay yangi matematika emas**. U maʼlum oilaga mansub.
Quyida kim nima qilgani va BZT-R da nima yangi ekani koʻrsatilgan.

## 1. Mavjud tizimlar

| Tizim | Muallif / yil | Asosiy gʻoya | BZT-R bilan qarindoshlik |
|---|---|---|---|
| **Level-index (LI / SLI)** | Clenshaw & Olver, 1984 | son = daraja + indeks, iterativ logarifm | eng yaqin qarindosh: «qatlamlar» tushunchasi |
| **Posit / unum** | J. Gustafson, 2015 | aniqlik 1 atrofida quyuqlashadi (tapered precision) | «halqalar» gʻoyasining analogi |
| **Decimal floating point** | IEEE 754-2008 | oʻnlik koʻrsatkich + mantissa | «yadro + halqa + mantissa» shakli |
| **LNS** | 1970-yillar | sonning logarifmi saqlanadi | koʻpaytirish arzonligi |
| **Interval arifmetika** | 1960-yillar | xato oldindan eʼlon qilinadi | «halqa = xato chegarasi» |
| **Bignum / ratsional** | — | yaxlitlash yoʻq | BZT-R yaxlitlaydi, bu yerda emas |
| **Bisection / arithmetic coding** | axborot nazariyasi | har qadam — bitta aniqlashtirish | halqa = qadam |

## 2. Besh mezon boʻyicha ball (1–5)

| Mezon | BZT-R | posit | float32 | turgʻun | LNS | bignum | interval |
|---|---|---|---|---|---|---|---|
| Chegara aniqligi | **5** | 4 | 2 | 3 | 3 | 5 | 4 |
| Dinamik diapazon | 3 | 4 | **5** | 1 | **5** | 2 | 3 |
| Bit tejamkorligi | **5** | 4 | 2 | 2 | 3 | 1 | 2 |
| Apparat soddaligi | 4 | 2 | 3 | **5** | 2 | 1 | 3 |
| Xato kafolati | **5** | 3 | 1 | 3 | 2 | **5** | **5** |
| **Jami (25)** | **22** | 17 | 13 | 14 | 15 | 13 | 15 |

Ballar — muhandislik baho (oʻlchov emas), lekin har biri `docs/RESULTS.md` dagi raqamlarga tayanadi.

## 3. BZT-R da nima yangi

1. **4 maydonli kod:** `(yadro, rejim tana/halqa, halqa raqami, mantissa)` — shu tartibda rasmiylashtirilgani topilmadi.
2. **«1 — yangi yadro» qoidasi** va halqa hisobining har yadroda noldan boshlanishi.
3. **Halqa raqami = xato koʻrsatkichi:** `xato ≤ 0.5 · 10^-(p+k+1)`. Son **oʻz aniqligini oʻzi aytadi**.
4. **Siqish tricki:** yetakchi 9 lar 20 bit emas, **4 bit** bilan yoziladi → 1.3–1.4× qoʻshimcha.

## 4. BZT-R qayerda yutqazadi

| Vaziyat | Kim yutadi | Sabab |
|---|---|---|
| 10⁻³⁰ … 10³⁰ diapazon | float | koʻrsatkich maydoni |
| Qoʻshish tezligi | float, turgʻun | yadro koʻchirish qoʻshimcha qadam |
| Aniq butun son (pul) | bignum / int | BZT-R yaxlitlaydi |
| Apparat | float | IEEE hamma joyda |
| Oʻrtacha xotira | float16 | 16 bit vs 18.8 bit |
| Yoʻqotishsiz qaytarish | bignum | BZT-R xatoni eʼlon qiladi |

## 5. Xulosa

> **BZT-R — yangi raqam tizimi emas, bu chegara tilidagi raqam tizimi.**
> U sonning qanchalik katta ekanini emas, **chegaraga qanchalik yaqin** ekanini birinchi oʻringa qoʻyadi.

Mualliflik daʼvosi shu asosda qoʻyilishi kerak: **yangi son formati va siqish kodi** — «yangi matematika» emas.

## Manbalar

- C. W. Clenshaw, F. W. J. Olver, «Beyond floating point», *J. ACM* 31(2), 1984.
- J. L. Gustafson, J. D. Yonemoto, «Beating floating point at its own game: Posit arithmetic», *Supercomputing Frontiers and Innovations*, 2017.
- IEEE 754-2008, «Standard for Floating-Point Arithmetic» (decimal formats).
- R. E. Moore, *Interval Analysis*, 1966.
- E. E. Swartzlander, A. G. Alexopoulos, «The sign/logarithm number system», *IEEE Trans. Computers*, 1975.

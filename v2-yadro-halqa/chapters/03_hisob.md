# 3-bob. Hisob-kitob: BZT va boshqa nazariyalar

## 3.1. Kim bilan solishtiramiz

| Tizim | Aniqlik | Qamrov | Tartib | `inf`/`nan` |
|---|---|---|---|---|
| float16 [Manba] | 4.9·10⁻⁴ | 9.6 dekada | bor | bor |
| float32 [Manba] | 6·10⁻⁸ | 83 dekada | bor | bor |
| float64 [Manba] | 1.1·10⁻¹⁶ | 616 dekada | bor | bor |
| turgʻun nuqta (fixed) | 5·10⁻⁷ (bir xil) | chekli | bor | yoʻq |
| logarifmik (LNS) [Manba] | nisbiy, bir xil | keng | bor | bor |
| posit [Manba] | 1 ga yaqin oshadi | oʻzgaruvchan | bor | bor |
| **BZT-R (bu kitob)** | **chegara yaqinida oshadi** | yadro × halqa | **butun son bilan** | **yoʻq** |

**Posit bilan farqi [Manba].** Posit (Gustafson, 2017) ham 1 ga yaqin sonlarda aniqlikni oshiradi — bu «regime» maydoni orqali boʻladi. Lekin posit **1 atrofida** aniqlikni oshiradi, BZT-R esa **har bir butun son atrofida** oshiradi: 1, 2, 3, 1000 — hammasi yadro boʻla oladi. Bundan tashqari BZT-R da «yadro» tushunchasi bor: son qaysi butun songa tegishli ekani kodda koʻrinib turadi.

## 3.2. Chegara yaqinida aniqlik

*p* = 6, 1 − π·10^{−(k+1)} koʻrinishidagi sonlar [Oʻlchov]:

| Halqa | Son | Turgʻun nuqta xatosi | BZT-R xatosi | Yutuq |
|---|---|---|---|---|
| 0 | 0.685840734641 | 2.65·10⁻⁷ | 2.65·10⁻⁷ | 1× |
| 1 | 0.968584073464 | 7.35·10⁻⁸ | 3.46·10⁻⁹ | 21× |
| 2 | 0.996858407346 | 4.07·10⁻⁷ | 3.46·10⁻¹⁰ | 1 176× |
| 3 | 0.999685840735 | 1.59·10⁻⁷ | 3.46·10⁻¹¹ | 4 598× |
| 4 | 0.999968584073 | 4.16·10⁻⁷ | 3.46·10⁻¹² | 120 067× |
| 5 | 0.999996858407 | 1.42·10⁻⁷ | 3.46·10⁻¹³ | 408 767× |
| 6 | 0.999999685841 | 3.14·10⁻⁷ | 3.46·10⁻¹⁴ | 9 069 536× |
| 8 | 0.999999996858 | 3.14·10⁻⁹ | 3.33·10⁻¹⁶ | 9 432 317× |

[[FIG:fig_r3_error.png|3.1-rasm. Xatolik chegaragacha masofaga bogʻliq. Turgʻun nuqta tekis, BZT-R esa 10 barobar qadamda tushadi.]]

Bu jadval butun nazariyaning yadrosi: **bir xil 27 bit, lekin chegara yaqinida million barobar aniqlik.**

## 3.3. Katastrofik ayirish

Amaliy misol. 1 − 10⁻⁷ ni hisoblaymiz:

| Usul | Natija | Xato |
|---|---|---|
| float32 | 1.192093·10⁻⁷ | **19 %** |
| BZT-R | 9.99999997·10⁻⁸ | **0.00003 %** |

Sabab: float32 da 1 − 10⁻⁷ soni 32 bitga sigʻmaydi va eng yaqin qiymatga yumaloqlanadi. BZT-R da esa bu son 6-halqada turadi: *d* = 10⁻⁷, *y* = 1.0 — va u **aniq** yoziladi.

Bunday ayirish fizika, astronomiya va kvant hisoblarida juda koʻp uchraydi: ikkita katta son ayirilib, kichik farq qoladi. Bu yerda BZT-R aniq foyda beradi.

## 3.4. Bitlar tejamkorligi

1·10⁻⁶ mutlaq xatolik talab qilinsa [Oʻlchov]:

| Halqa | BZT-R bit | Turgʻun bit | Tejaldi |
|---|---|---|---|
| 0 | 30 | 27 | −3 |
| 1 | 27 | 27 | 0 |
| 2 | 23 | 27 | 4 |
| 3 | 20 | 27 | 7 |
| 4 | 17 | 27 | 10 |
| 5 va yuqori | 13 | 27 | 14 |

[[FIG:fig_r2_bits.png|3.2-rasm. Halqa raqami oshgani sari kod qisqaradi; turgʻun nuqta esa 27 bitda qotib turadi.]]

Yaʼni chegara yaqinida **kod ikki barobar qisqaradi**, aniqlik esa oshadi. Bu — «xona oshganda kod qisqaradi» degan gʻoyaning oʻlchangan koʻrinishi.

[[FIG:fig_ch3_compare.png|3.3-rasm. Bit/son: float32, float16, turgʻun nuqta va BZT-R halqalari boʻyicha.]]

## 3.5. Oʻrtacha holat

Ikki xil maʼlumot turi, 200 000 son, 10⁻⁶ xatolik talabi [Oʻlchov]:

| Maʼlumot | BZT-R | Turgʻun nuqta | Nisbat |
|---|---|---|---|
| Chegara maʼlumoti (1 − u·10⁻ᵏ) | **18.8 bit** | 27.0 bit | **1.44×** |
| Softmax ehtimolliklar (85 % 1 ga yaqin) | **20.5 bit** | 27.0 bit | **1.32×** |

Yaʼni oʻrtacha holatda 1.3–1.4 barobar tejash bor. Bu 10 barobar emas — va men buni 10 barobar deb aytmayman.

## 3.6. Nima uchun bu muhim

1. **AI** — softmax chiqishlari 1 ga yaqin boʻladi (model ishonchli boʻlsa). Bu yerda BZT-R 1.3× tejaydi va aniqlikni oshiradi.
2. **Kosmik hisob** — 1 − 10⁻ᵏ koʻrinishidagi sonlar (fazalar, ehtimolliklar, qoldiqlar) koʻp.
3. **Kvant** — amplitudalar moduli 1 ga yaqin boʻlishi mumkin; oʻlchov natijalari shu koʻrinishda.

## 3.7. Bob xulosasi

- BZT-R positdan farq qiladi: aniqlik har bir butun son atrofida oshadi [Manba][Gʻoya].
- Chegara yaqinida yutuq 21× dan 9.4 mln× gacha [Oʻlchov].
- Katastrofik ayirishda xato 19 % dan 0.00003 % ga tushadi [Oʻlchov].
- Kod 27 bitdan 13 bitgacha qisqaradi [Oʻlchov].
- Oʻrtacha holatda 1.3–1.4× tejash — 10× emas [Oʻlchov].

---

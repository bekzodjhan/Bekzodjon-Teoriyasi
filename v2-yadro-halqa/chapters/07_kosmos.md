# 7-bob. Kosmos va AI

## 7.1. Kosmik oʻlchov

Astronomiyada sonlar ikki koʻrinishda keladi:

1. **kattaliklar** — masofa, massa, vaqt (10⁻³⁵ … 10²⁶ m);
2. **kichik farqlar** — 1 − *x* koʻrinishidagi qoldiqlar: qizil siljish, fazalar, ehtimolliklar, orbital qoldiqlar.

Birinchi guruh uchun polosali format (oldingi kitobdan) yaxshi. Ikkinchi guruh uchun esa **aynan BZT-R** kerak: 1 − 10⁻⁷ kabi sonlar float32 da buziladi, BZT-R da aniq yoziladi [Oʻlchov].

**Misol.** Qizil siljish *z* = 10⁻⁷ boʻlsa, 1 + *z* ni hisoblash float32 da xato beradi (chunki 1 + 10⁻⁷ yumaloqlanadi). BZT-R da *z* ning oʻzi halqada turadi va aniq saqlanadi.

## 7.2. AI: softmax va ishonch

Model chiqishida softmax ehtimolliklar 0 … 1 oraliqda. Model ishonchli boʻlsa, eng katta ehtimollik **1 ga yaqin** boʻladi: 0.999, 0.9999.

Bu aynan BZT-R ning kuchli tomoni [Oʻlchov]:

| Maʼlumot | BZT-R | Turgʻun nuqta | Nisbat |
|---|---|---|---|
| Softmax (85 % 1 ga yaqin) | 20.5 bit | 27.0 bit | 1.32× |
| Chegara maʼlumoti | 18.8 bit | 27.0 bit | 1.44× |

Yaʼni **ishonchli model kamroq bit bilan, aniqroq saqlanadi**.

## 7.3. Xotira va energiya

1 milliard parametr [Oʻlchov]:

| Format | Hajm |
|---|---|
| float32 | 4.00 GB |
| float16 | 2.00 GB |
| BZT-R (halqa) | 2.35 GB |
| 4 bit + entropiya | **0.43 GB** |
| 4 bit + halqa | **≈0.35 GB** |

**Energiya haqida ehtiyot boʻlish kerak.** Model ishlaganda energiya ikki qismga boʻlinadi: hisoblash va xotira trafigi. 4 bitli saqlash ikkinchisini 8 barobar kamaytiradi, birinchisiga tegmaydi.

| Model turi | Xotira ulushi | Kutilgan tejash |
|---|---|---|
| Katta til modeli | 40–60 % | 25–45 % |
| Kichik model | 10–20 % | 5–15 % |

Bu **hisob-kitob**, oʻlchov emas [Gipoteza]. Tekshirish uchun bir xil modelni ikki rejimda ishga tushirib energiya oʻlchanadi.

[[FIG:fig_ch7_memory.png|7.1-rasm. 1 mlrd parametr uchun xotira: float32 4.00 GB → 4 bit + halqa 0.35 GB.]]

## 7.4. Superkompyuter haqida

Siz aytganda: «katta hajmli kompyuterlar, protsessorlar, videokartalar, operativkalar, HDD, SSD lar kerak boʻlmaydi».

Bu yerda aniq boʻlish kerak:

| Daʼvo | Holat |
|---|---|
| 12× kam xotira kerak | **[Oʻlchov]** — 4.6-band |
| 12× kam disk kerak | **[Oʻlchov]** — oqibat |
| Hisoblash 12× tez boʻladi | **[Rad]** — notoʻgʻri: hisoblash alohida |
| Superkompyuter umuman kerak emas | **[Rad]** — model oʻlchami va aniqlik talabiga bogʻliq |
| Oddiy kompyuter super bilan bir xil hajmda ishlay oladi | **[Gipoteza]** — T1 tajribasi koʻrsatadi |

Yaʼni **xotira va saqlash** haqiqatan kamayadi — bu katta foyda. Lekin hisoblash quvvati oʻrnini bosmaydi: 4 bitli model ham milliardlab amal bajaradi.

## 7.5. Nima uchun bu foydali

1. **Kamroq apparat** — bitta serverda koʻproq model.
2. **Kamroq energiya** — kamroq xotira trafigi.
3. **Kamroq material** — kamroq disk va xotira moduli (aniq raqam ishlab chiqaruvchi maʼlumotiga bogʻliq [Gipoteza]).
4. **Aniqroq natija** — chegara yaqinida xato million barobar kam.

## 7.6. Bob xulosasi

- Kosmik kichik farqlar uchun BZT-R aniq foyda beradi [Oʻlchov].
- Softmax maʼlumotida 1.32× tejash [Oʻlchov].
- 1 mlrd parametr: 4.00 GB → 0.35 GB [Oʻlchov].
- «Superkompyuter kerak emas» — notoʻgʻri; xotira kamayadi, hisoblash qoladi [Rad].
- Energiya tejashi hisob-kitob darajasida [Gipoteza].

---

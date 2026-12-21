# 2-bob. Matematik asos

## 2.1. Taʼriflar

**Taʼrif 2.1 (yadro).** *x* ∈ ℝ uchun yadro — *n* = ⌊*x*⌋, ichki qism — *f* = *x* − *n* ∈ [0, 1).

**Taʼrif 2.2 (halqa).** *j* ≥ 0 butun son uchun *j*-halqa:

$$H_j = [1 − 10^{−(j+1)}, 1 − 10^{−j})$$

Yaʼni 1-halqa [0.9, 0.99), 2-halqa [0.99, 0.999), 3-halqa [0.999, 0.9999).

**Taʼrif 2.3 (kod).** Kod toʻrtlikdir:

$$code = (n, mode, k, m)$$

- *n* — yadro (24 bit);
- *mode* ∈ {tana, halqa} (1 bit);
- *k* — halqa raqami (4 bit, 0 … 15);
- *m* — mantissa: *p* xonali butun son (p = 6 uchun 20 bit).

**Dekodlash:**

$$x = n + m/10^{p} (tana), x = n + 1 − (m/10^{p})·10^{−(k+1)} (halqa)$$

[[FIG:fig_ch2_intervals.png|2.1-rasm. Halqalar — ichma-ich oraliqlar: har halqa oldingisining ichida yotadi, oxirida 1 yangi yadro boʻladi.]]

## 2.2. Teorema 1: bir qiymatlilik

**Teorema 2.1 [Isbot].** *Har bir kod bitta sonni beradi va har bir son (p xonagacha) bitta kanonik kodga ega.*

**Isbot.** Dekodlash formulasi deterministik: *n*, *k*, *m* maʼlum boʻlsa, qiymat yagona. Teskari tomonda: *n* = ⌊*x*⌋ yagona; *f* yagona; *d* = 1 − *f* yagona; *k* — *d* qaysi [10^{−(k+1)}, 10^{−k}) oraliqda yotishi bilan yagona (oraliqlar kesishmaydi); *m* = round(*y*·10^*p*) yagona. Chegara holatlari (y → 10) kanonik qilib toʻgʻrilanadi: *y* = 10 boʻlsa, *k* bittaga kamayadi va *m* = 10^*p*. ■

**Tekshirish [Oʻlchov].** 20 000 tasodifiy sonda yozib-oʻqish: eng katta xatolik nazariy chegaradan **1.000** barobardan oshmadi.

## 2.3. Teorema 2: xatolik chegarasi

**Teorema 2.2 [Isbot].** *p* xonali mantissa uchun:

- tana rejimida |Δx| ≤ 0.5·10^{−p};
- halqa *k* da |Δx| ≤ 0.5·10^{−(p+k+1)}.

**Isbot.** Tana: *m* yaxlitlanadi, qadam 10^{−p}, xato yarim qadam. Halqa: *x* = *n* + 1 − (*m*/10^*p*)·10^{−(k+1)}, demak *m* dagi yarim qadam 10^{−(p+k+1)} ni beradi. ■

**Natija.** p = 6 uchun:

| Halqa | Kafolatlangan xatolik |
|---|---|
| tana | 5·10⁻⁷ |
| 1 | 5·10⁻⁹ |
| 2 | 5·10⁻¹⁰ |
| 3 | 5·10⁻¹¹ |
| 5 | 5·10⁻¹³ |
| 8 | 5·10⁻¹⁶ |

Yaʼni **har halqa 10 barobar aniqlik qoʻshadi, lekin kod uzunligi oʻzgarmaydi** — faqat 4 bitli halqa raqami bittaga oshadi.

## 2.4. Teorema 3: tartib

**Teorema 2.3 [Isbot].** *Kodlar leksikografik tartibda solishtiriladi va bu tartib son tartibiga mos keladi.*

**Isbot.** Avval yadro solishtiriladi (butun sonlar). Bir xil yadroda: tana qiymatlari halqa qiymatlaridan kichik (tana ≤ 0.9, halqa > 0.9). Halqalar ichida kichik *k* — chegaradan uzoqroq — kichik son; bir xil *k* da katta *m* — chegaraga yaqinroq — katta son. Har qadam qatʼiy, demak tartib toʻliq. ■

**Tekshirish [Oʻlchov].** 20 000 tartiblangan sonda **0 ta buzilish**.

Bu xossa amaliy jihatdan muhim: solishtirish uchun suzuvchi nuqta apparati kerak emas — oddiy butun son taqqoslash yetarli. `nan` bilan solishtirish muammosi ham yoʻq, chunki `nan` yoʻq.

## 2.5. Oʻtish qoidasi

**Qoida 2.1 [Isbot].** *Agar halqa k = 15 dan oshsa yoki f → 1 boʻlsa, yadro bittaga oshadi va halqa 0 ga qaytadi.*

$$(n, halqa, k, y) → (n + 1, tana, 0, 0)$$

**Isbot.** 1.5-banddagi uzluksizlik teoremasidan kelib chiqadi: *d* → 0 da qiymat 1 ga intiladi, yadro esa ⌊*x*⌋ boʻyicha sakraydi. ■

**Amaliy natija.** 16 ta 9 dan keyin (k = 15 — eng chuqur halqa) son 1.0 boʻladi. Yaʼni **halqalar soni chekli (16 ta), lekin bu cheklov «cheksizlik yoʻq» degani emas**: yadro cheksiz koʻpayadi.

[[FIG:fig_ch2_transition.png|2.2-rasm. Yadro almashinuvi: 0.9999 → 1.0000 → 1.9999; har sakrashda yadro bittaga oshadi.]]

## 2.6. Rekursiya: yadro ichida yadro

Model rekursiv: har bir yadro oʻz ichida yana yadro va halqalarga ega boʻlishi mumkin. Bu «trillionlab xonalar» gʻoyasining matematik koʻrinishi.

| Qatlam | Nima | Misol |
|---|---|---|
| 1 | yadro | 0, 1, 2 |
| 2 | halqa | 0.9, 0.99, 0.999 |
| 3 | halqa ichidagi mantissa | 0.9997 |
| 4 | mantissa ichidagi yana halqa | 0.99979999 |

Har qatlam oldingi qatlamning qoldigʻini yozadi. Demak son cheksiz aniqlikda yozilishi mumkin — faqat qatlam qoʻshiladi, format esa buzilmaydi.

## 2.7. Cheklovlar

Bu yerda ochiq gapiraman.

1. **Halqa soni 15 ta** (4 bit). 16 ta 9 dan keyin yangi yadro ochiladi. Bu yetarli, chunki 16 ta 9 — bu 10⁻¹⁶ aniqlik, yaʼni float64 darajasi.
2. **Yadro maydoni 24 bit** — 16 milliongacha butun son. Kattaroq sonlar uchun 32 yoki 40 bit kerak; bu formatni buzmaydi, faqat maydonni kengaytiradi.
3. **Manfiy sonlar** — ishora biti bilan; model oʻzgarmaydi.
4. **Bu format tezlikni oʻzi oshirmaydi.** Tezlik apparat va algoritmga bogʻliq; buni 6-bobda va 8-bobdagi T3 tajribasida aytaman.

## 2.8. Bob xulosasi

- Kod 4 maydonli: yadro, rejim, halqa, mantissa [Isbot].
- Bir qiymatlilik isbotlangan va 20 000 sonda tekshirilgan [Isbot][Oʻlchov].
- Xatolik halqa bilan 10 barobar qadamda kamayadi [Isbot].
- Tartib leksikografik, `nan` yoʻq [Isbot][Oʻlchov].
- 1 ga yetganda yangi yadro ochiladi [Isbot].

---

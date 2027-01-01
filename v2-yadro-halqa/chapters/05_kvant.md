# 5-bob. Kvant: oʻlchov daraxti va til

## 5.1. Halqalar — bu oʻlchov daraxti

Oʻxshatish sifatida (bu kvant mexanikasi qonuni emas) intervalni ketma-ket aniqlashtirishni tasavvur qilaylik:

1. birinchi oʻlchov: natija [0, 1) oraliqda, qoʻpol;
2. ikkinchi oʻlchov: interval 10 barobar torayadi;
3. uchinchi: yana 10 barobar.

Bu **daraxt**: har tugun 10 ta bolaga boʻlinadi. Halqa raqami *k* — daraxtdagi qatlam; mantissa *y* — shu qatlamdagi shox.

| Kvant | BZT-R |
|---|---|
| holat vektori, amplitudalar | sonlar 0 … 1 |
| ketma-ket oʻlchov | halqa qoʻshilishi |
| ehtimollik taqsimoti | halqa + mantissa |
| kollaps | yadro chegarasi (0 yoki 1) |

Demak BZT-R — **oʻlchov daraxtining manzil yozuvi**: «qaysi shoxga tushdik» degan savolga aniq javob.

**Ochiq gap.** Bu kvant mexanikasini oʻzgartirmaydi. Born qoidasi, unitar evolyutsiya, chalkashlik — hammasi oʻz joyida. BZT-R faqat **natijani yozish va uzatish** tilini beradi.

[[FIG:fig_ch5_tree.png|5.1-rasm. Oʻlchov daraxti: har qatlam 10 barobar aniqlashtiradi — bu halqalar ketma-ketligi bilan bir xil.]]

## 5.2. Nima uchun 0 … 1 muhim

Kvant hisoblashda deyarli hamma narsa 0 … 1 oraliqda yashaydi:

- ehtimolliklar (0 … 1);
- amplituda modullari (0 … 1);
- normallashtirilgan energiyalar (0 … 1);
- fazalar (aylanaga keltirilganda 0 … 1).

Va aynan shu oraliqda sonlar **chegaraga yaqin** boʻladi: ehtimollik 0.9999 koʻp uchraydi (ishonchli holat), 0.0001 ham (kam uchraydigan holat). BZT-R aynan shu joyda aniqlikni oshiradi [Oʻlchov].

## 5.3. Cheksizlik yoʻq

Kvant hisoblashda `inf` va `nan` ayniqsa xavfli: ular butun amplituda vektorini buzadi va natija maʼnosiz boʻladi.

BZT-R da:

- toʻyinish flagi bor, `inf` yoʻq;
- `nan` umuman yoʻq (0/0 holati alohida belgilanadi);
- tartib toʻliq, demak solishtirish deterministik.

Bu — kichik, lekin amaliy farq: xatoni topish osonlashadi.

## 5.4. Shumaxer chegarasi

Bu yerda chegarani aniq aytaman [Manba].

Bir xil manbadan olingan juda koʻp nusxa uchun kvant holatlarini von Neumann entropiyasidan ortiq siqib boʻlmaydi (Schumacher, asimptotik chegara):

$$S(ρ) = −Tr(ρ log₂ ρ)$$

Yaʼni *n* ta nusxa uchun taxminan *n·S(ρ)* **kubit** kerak. BZT-R bu chegarani **oʻzgartirmaydi** va bunday daʼvo qilmaydi.

**Nima qiladi?** Klassik tomonni tartibga soladi:

1. buyruqni aniq yozadi (birlik, aniqlik, byudjet);
2. natijani aniq saqlaydi (har sonning aniqligi bilan);
3. solishtirishni deterministik qiladi.

Amalda xatolarning katta qismi aynan shu yerda boʻladi.

## 5.5. Buyruq va natija formati

**Buyruq:**

| Maydon | Maʼnosi | Misol |
|---|---|---|
| vazifa | nima hisoblanadi | molekula energiyasi |
| birlik | qaysi birlikda | Hartree |
| aniqlik | qanday xato kerak | 1.6·10⁻³ |
| byudjet | qancha xato ruxsat | 10⁻² |
| takrorlar | necha marta oʻlchash | 10 000 |

**Natija:** har bir qiymat `(yadro, halqa, mantissa, birlik, aniqlik)` koʻrinishida. Shunda natija fayli «qanchalik ishonchli?» degan savolga **oʻzi** javob beradi.

## 5.6. Nima tekshiriladi

| Tajriba | Nima | Mezon |
|---|---|---|
| T4 | natija konteyneri | ≥ 20 % kam bayt, aniqlik oʻqiladi |
| T5 | siferblatni odam oʻqishi | xato ≥ 95 % aniqlanadi |

Mezonlar oldindan yozilgan.

## 5.7. Bob xulosasi

- Halqalar — oʻlchov daraxtining manzil yozuvi [Gʻoya].
- 0 … 1 oraliqda aniqlik oshadi — kvant natijalari uchun foydali [Oʻlchov].
- Shumaxer chegarasi oʻzgarmaydi [Manba].
- `inf`/`nan` yoʻq, tartib toʻliq [Isbot].
- T4 va T5 bilan tekshiriladi.

---

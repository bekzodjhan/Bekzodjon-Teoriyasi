# 1-bob. Yadro va halqalar

## 1.1. Gʻoya

**[Gʻoya]** Men buni shunday taʼriflaganman:

> “Yadro bu nol. Atrofida aylanadigan halqalar. Nol atrofida 1 gacha boʻlgan chiqish sonlar. Trillionlab xonalar cheksiz boʻlsa ham, xonalar hammasi halqalar qoʻshilishi va ichida hisoblashi imkonini beradi. Birinchi halqa 100 talikgacha son — 0.99 gacha, ikkinchi halqa 0.999 gacha, uchinchi halqa 0.9999 gacha. Mana shu sxemada raqamlar siqiladi va hisoblash bolaveradi.”

Bu gapda uchta qatʼiy fikr bor:

1. **Yadro** — butun son (0, 1, 2, …). U sonning «uyi».
2. **Halqa** — yadro chegarasidan masofa: 0.9 … 0.99 — birinchi halqa, 0.99 … 0.999 — ikkinchi, va hokazo.
3. **Cheksizlik yoʻq** — xona oshganda yangi halqa qoʻshiladi, son esa oʻsha yerda hisoblanadi.

## 1.2. Uch muammo

Nima uchun bu kerak? Uch sabab bor.

**Birinchi — 1 ga yaqin sonlarda aniqlik yoʻqoladi.** float32 da 1 − 10⁻⁷ ni hisoblasangiz, natija 1.192·10⁻⁷ chiqadi — xato **19 %**. Sabab: 1 ga yaqin sonlar orasidagi masofa juda kichik, format esa hamma joyda bir xil aniqlik beradi.

**Ikkinchi — cheksizlik.** Har qanday format chegarada tugaydi. Tugaganda `inf` yoki `nan` chiqadi va butun hisoblash zanjiri buziladi.

**Uchinchi — kod hajmi.** Har bir son 32 bit. Millionlab sonlar bilan ishlaganda bu xotira, energiya va vaqt demakdir.

Yadro-halqa modeli uchalasiga ham javob beradi: chegara yaqinida aniqlik oshadi, `inf` yoʻq, son esa kamroq bit oladi.

## 1.3. Model

Har bir son ikki qismga boʻlinadi:

$$x = n + f, n = ⌊x⌋, f ∈ [0, 1)$$

- *n* — yadro;
- *f* — yadro ichidagi oʻrin.

Agar *f* oddiy son boʻlsa (0 … 0.9), u **tana** rejimida yoziladi: *p* xona bilan.

Agar *f* 1 ga juda yaqin boʻlsa, yaʼni *d* = 1 − *f* kichik boʻlsa, son **halqa** rejimida yoziladi:

$$f = 1 − y · 10^{−(k+1)}, y ∈ [1, 10)$$

bu yerda *k* — halqa raqami (nechta 9 borligi), *y* — halqa ichidagi mantissa.

**Misol.** 0.9997 soni:

- yadro 0;
- *d* = 0.0003 = 3·10⁻⁴;
- demak *k* = 3 (uchta 9), *y* = 3.0;
- kod: **(yadro 0, halqa 3, mantissa 3.0)** → yozuvi `0.9997`.

Bir qarashda koʻrinadi: **uchta 9 ni yozish uchun 4 bit yetarli**, chunki ular «halqa 3» degan bitta raqamda turibdi.

[[FIG:fig_r1_nucleus.png|1.1-rasm. Yadro va halqalar. Markazda 0; halqalar 0.99, 0.999, 0.9999, 0.99999.]]

## 1.4. Siferblat: qanday oʻqiladi

Keyingi sahifadagi rasm butun nazariyani bir varaqda koʻrsatadi. Uni hech qanday matematika bilmasa ham oʻqish mumkin.

[[FIG:full_siferblat.png|1.2-rasm. Siferblat: markazda yadro, atrofida halqalar va tashqi darajalar.]]

**Besh qadam:**

| Qadam | Nimani koʻrasiz | Maʼnosi |
|---|---|---|
| 1 | markazdagi **0** | yadro — son shu yerdan boshlanadi |
| 2 | **0.9 → 0.99 → 0.999** halqalari | har halqa 10 barobar aniqlik qoʻshadi |
| 3 | **1** ga yetish | 1 ning oʻzi yangi yadro boʻladi |
| 4 | **100** va undan keyin | ichki aylana toʻladi, tashqi halqa ochiladi |
| 5 | **10³, 10⁶, 10⁹ …** | har daraja — yangi qatlam |

**Oddiy tilda aytganda:** sonni «qanchalik katta» deb emas, «qaysi yadroning qaysi halqasida» deb yozamiz. Shuning uchun 0.9999999 kabi son yoʻqolmaydi — u shunchaki chuqurroq halqada turadi.

**Nima uchun bu tushunarli?** Chunki har bir halqa — bitta savolga javob: «son chegaraga yaqinmi?» Ha boʻlsa — keyingi halqaga oʻtamiz. Bu — xuddi «issiq-sovuq» oʻyiniga oʻxshaydi: har qadamda aniqroq boʻladi.

Butun tizimning plakati (A3, alohida fayl sifatida ham beriladi):

[[FIG:wide_poster.png|1.3-rasm. BZT-R plakati: yadro, halqalar, prinsiplar va afzalliklar bir varaqda.]]

[[FIG:fig_ch1_stages.png|1.4-rasm. Besh bosqich: ichki aylana → quyosh halqasi → nur qatlami → kosmik halqa → cheksiz kengayish.]]

## 1.5. 1 — yangi yadro

Modelning eng muhim qoidasi: **son 1 ga yetganda, u yangi yadro boʻladi.**

| Son | Yadro | Rejim | Yozuv |
|---|---|---|---|
| 0.9 | 0 | tana | 0.9 |
| 0.99 | 0 | halqa 1 | 0.99 |
| 0.999 | 0 | halqa 2 | 0.999 |
| 0.9999 | 0 | halqa 3 | 0.9999 |
| 1.0 | **1** | tana | 1 |
| 1.5 | 1 | tana | 1.5 |
| 1.9999 | 1 | halqa 3 | 1.9999 |
| 2.0 | **2** | tana | 2 |

Yaʼni halqalar hech qachon «cheksiz» boʻlib ketmaydi: ular yadro chegarasiga yetganda **yangi yadro ochiladi va halqa hisobi noldan boshlanadi**.

**Teorema 1.1 [Isbot].** *Oʻtish uzluksiz: x → 1⁻ da kod (0, halqa k, y) → (1, tana, 0) ga intiladi, va bu ikki koʻrinish bir xil qiymatni beradi.*

**Isbot.** *k* → ∞ da *d* = *y*·10^{−(k+1)} → 0, demak *x* = 1 − *d* → 1. Yadro ⌊*x*⌋ esa 1 ga sakraydi va *f* = 0 boʻladi. Ikkala yoʻl ham 1 ni beradi. ■

Amalda bu shuni bildiradi: 0.999999999 va 1.0 orasida «teshik» yoʻq — faqat halqa soni oʻsadi.

## 1.6. Nima uchun bu kvantga oʻxshaydi

Kvant oʻlchovida natija asta-sekin aniqlashadi: birinchi oʻlchov qoʻpol javob beradi, keyingisi uni aniqlashtiradi, yana keyingisi yana. Har qadam oldingi intervalni ikkiga (yoki oʻnga) boʻladi.

Halqalar ham xuddi shunday: har yangi halqa oldingi intervalni yana 10 marta boʻladi.

| Kvant oʻlchovi | Yadro-halqa kodi |
|---|---|
| holat ehtimoli 0 … 1 | yadro ichidagi *f* |
| har oʻlchov intervalni aniqlashtiradi | har halqa *d* ni 10 marta kichraytiradi |
| natija ehtimollik bilan | natija aniq kod bilan |
| `inf` yoʻq, faqat taqsimot | `inf` yoʻq, faqat halqa |

Demak halqalar — **oʻlchov daraxtining manzil yozuvi**: qaysi shoxga tushganingizni aytadi. Bu 5-bobda batafsil yoziladi.

**Ochiq aytaman:** bu «kvant fizikasiga teng» degani emas. Bu — **bir xil tuzilma**: ikkalasi ham intervalni ketma-ket aniqlashtiradi. Fizik qonunlar bu yerda oʻzgarmaydi.

## 1.7. Kitobning tuzilishi

| Bob | Nima haqida |
|---|---|
| 1 | Yadro va halqalar (shu bob) |
| 2 | Matematik asos: kod, teoremalar, oʻtish |
| 3 | Hisob-kitob: BZT vs float, fixed, posit |
| 4 | Siqish: 1 TB → 100 GB tekshiruvi |
| 5 | Kvant: oʻlchov daraxti va til |
| 6 | Algoritmlar va kod hajmi |
| 7 | Kosmos va AI |
| 8 | Institut sinovi |
| 9 | Barcha hisoblash tizimlari bilan solishtirish |
| Ilova | Kod, jadvallar, lugʻat, adabiyotlar |

## 1.8. Bob xulosasi

- Model: yadro (butun son) + halqa (chegaragacha masofa) + mantissa [Gʻoya].
- 1 ga yetganda 1 yangi yadro boʻladi; oʻtish uzluksiz [Isbot].
- Chegara yaqinida aniqlik oshadi, chunki 9 lar 4 bitda turadi [Gʻoya][Oʻlchov].
- Halqalar — ketma-ket aniqlashtirish daraxti; kvant oʻlchovi bilan bir xil tuzilma [Gʻoya].

---

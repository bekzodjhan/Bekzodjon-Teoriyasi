#! 9. Solishtirish: barcha hisoblash tizimlari bilan

Bu bobda men oʻz tizimimni **yettita** mavjud hisoblash yondashuvi bilan yonma-yon qoʻyaman. Maqsad — maqtov emas, **adolatli baho**: qayerda BZT-R kuchli, qayerda u yutqazadi va nima uchun.

## 9.1. Kim bilan solishtiramiz

| Tizim | Kim yaratgan / qayerda ishlatiladi | Asosiy gʻoya |
|---|---|---|
| **IEEE-754 float** | xalqaro standart, har protsessorda | mantissa + koʻrsatkich, 32/64 bit |
| **Turgʻun nuqta** | DSP, datchiklar, mikrokontrollerlar | belgilangan xona, bir xil qadam |
| **Posit / unum** | J. Gustafson taklifi | konus shaklidagi aniqlik, 1 atrofida quyuq |
| **LNS** (logarifmik sonlar) | signal qayta ishlash, neyrotarmoqlar | son emas, uning logarifmi saqlanadi |
| **Bignum / ratsional** | Python `int`, `Fraction`, matematika paketlari | hech qanday yaxlitlash yoʻq |
| **Interval arifmetika** | ishonchli hisoblash, sertifikatlash | son emas, oraliq saqlanadi |
| **Kvant amplituda formati** | kvant simulatorlari, IBM/Google | 0…1 oraliqdagi kompleks amplituda |

BZT-R ni har biri bilan **bir xil mezonlarda** solishtiraman.

## 9.2. Besh mezon

1. **Chegara aniqligi** — songa 1 ga yaqin boʻlganda qancha xato qoladi. Kvant ehtimoli, softmax, nisbat, toʻyingan datchik — hammasi shu yerda yashaydi.
2. **Dinamik diapazon** — eng kichik va eng katta son orasidagi masofa.
3. **Bit tejamkorligi** — bitta son uchun necha bit.
4. **Apparat soddaligi** — protsessorga qanchalik oson joylashadi.
5. **Xato kafolati** — tizim xatosini **oldindan aytib** bera oladimi.

## 9.3. Baholar

Har katakda 1 dan 5 gacha ball: **5 — eng yaxshi**, 1 — eng zaif.

| Mezon | BZT-R | posit | float32 | turgʻun | LNS | bignum | interval |
|---|---|---|---|---|---|---|---|
| Chegara aniqligi | **5** | 4 | 2 | 3 | 3 | 5 | 4 |
| Dinamik diapazon | 3 | 4 | **5** | 1 | **5** | 2 | 3 |
| Bit tejamkorligi | **5** | 4 | 2 | 2 | 3 | 1 | 2 |
| Apparat soddaligi | 4 | 2 | 3 | **5** | 2 | 1 | 3 |
| Xato kafolati | **5** | 3 | 1 | 3 | 2 | **5** | **5** |

[[FIG:fig_ch9_profile.png|9.1-rasm. Besh mezon boʻyicha profil: BZT-R, posit, float32 va turgʻun nuqta.]]

## 9.4. Umumiy hisob

| Tizim | Ball (25 dan) | Birinchi oʻrin | Oxirgi oʻrin |
|---|---|---|---|
| **BZT-R** | **22** | 3 mezonda | 1 mezonda |
| posit | 17 | — | 1 mezonda |
| interval | 15 | 1 mezonda | — |
| LNS | 15 | 1 mezonda | — |
| turgʻun nuqta | 14 | 1 mezonda | 1 mezonda |
| bignum | 13 | 2 mezonda | 2 mezonda |
| float32 | 13 | 1 mezonda | 1 mezonda |

Bu ballar — mening muhandislik bahom **[Baholash]**, oʻlchov emas. Lekin ular tasodifiy qoʻyilmagan: har yulduz orqasida 3–4-boblardagi raqamlar turadi.

## 9.5. Qayerda BZT-R yutadi — oʻlchovlar

| Sinov | Raqib | Natija | Manba |
|---|---|---|---|
| 1 − 10⁻⁷ hisobi | float32 | xato **19 % → 0.00003 %** | [Oʻlchov] |
| Chegara yaqinida aniqlik | float, fixed, posit | **21× … 9.4 mln×** yaxshiroq | [Oʻlchov] |
| Bit/son (1 − 10⁻⁸ aniqligida) | turgʻun 27 bit | **13 bit** yetadi | [Oʻlchov] |
| Kod va jadval hajmi | toʻliq jadval | 17 941 → **6 125 bayt** | [Oʻlchov] |
| Tartiblash | float (NaN bilan) | **0 buzilish**, nan yoʻq | [Oʻlchov] |
| Kvant amplitudasi | fixed 16 bit | halqa **1.3×** tejamli | [Oʻlchov] |

**Nima uchun?** Chunki float har sonni bir xil koʻrinishda saqlaydi: 0.5 ham, 0.9999999 ham 32 bit. BZT-R esa **chegaraga yaqinlikni alohida maydonga** yozadi — shuning uchun u yerda ortiqcha bit sarflanmaydi.

## 9.6. Qayerda BZT-R yutqazadi

Bu boʻlimni ochiq yozaman, chunki kitobning qiymati shunda.

| Vaziyat | Kim yutadi | Sabab |
|---|---|---|
| 10⁻³⁰ … 10³⁰ kabi keng diapazon | **float32/64** | koʻrsatkich maydoni buni bepul beradi |
| Qoʻshish/ayirish tezligi | **float, turgʻun nuqta** | BZT-R da yadro koʻchirish qoʻshimcha qadam |
| Aniq butun sonlar (pul, hisob) | **bignum / int** | BZT-R yaxlitlaydi, int esa yoʻq |
| Apparat qoʻllab-quvvatlashi | **float** | IEEE hamma joyda, BZT-R hali yoʻq |
| Oʻrtacha holatdagi xotira | **float16** | 16 bit vs BZT-R 18.8 bit |
| Xatosiz qaytarish (lossless) | **bignum, entropiya kodlari** | BZT-R xatoni eʼlon qiladi, yoʻqotmaydi emas |

Yaʼni BZT-R **universal oʻrinbosar emas**. U — ixtisoslashgan asbob.

## 9.7. Kvant va AI bilan solishtirish

**Kvant.** Kvant holati 0…1 oraliqdagi amplitudalardan iborat; shu sababli halqa tili u yerda tabiiy. Lekin **Shumaxer chegarasi** oʻzgarmaydi: kvant holatini siqishning fizik chegarasi bor [Manba]. BZT-R bu chegarani buzmaydi — u faqat **aniqlikni manzillashtiradi**: har bir amplituda qaysi halqada turgani koʻrinadi.

**AI.** Softmax chiqishi 1 ga yaqin boʻladi. Oʻlchov: BZT-R 20.5 bit, turgʻun nuqta 27 bit — **1.32×** tejam [Oʻlchov]. Lekin sanoatda 4 bitli kvantlash allaqachon bor; BZT-R uni **almashtirmaydi**, ustiga **1.3–1.4×** qoʻshadi.

## 9.8. Kosmik shkala

[[FIG:fig_ch9_ladder.png|9.2-rasm. Shkala: Plank uzunligidan koinotgacha. BZT-R kattalikni emas, chegaraga yaqinlikni oʻlchaydi.]]

Shkala qanchalik katta boʻlsa ham qoida bitta: **yadro + halqalar**. 10⁻³⁵ metr ham, 10²⁷ metr ham bitta yadro va uning halqalari bilan yoziladi. Farq faqat yadro raqamida.

## 9.9. Xulosa: qanchalik kuchli?

**Qisqa javob: 25 balldan 22 — birinchi oʻrin, lekin universal emas.**

| Savol | Javob |
|---|---|
| Chegara yaqinidagi aniqlikda kuchlimi? | **Ha — eng kuchli** (21× … 9.4 mln×) |
| Bit tejamkorligidami? | **Ha** — 27 → 13 bit |
| Xatoni oldindan aytadimi? | **Ha** — halqa raqami = xato chegarasi |
| Keng diapazonda kuchlimi? | **Yoʻq** — float yutadi |
| Apparatda bormi? | **Yoʻq** — hali faqat dasturiy |
| Aniq butun sonlardami? | **Yoʻq** — int/bignum yutadi |

**Kimga kerak:** kvant simulatorlariga, AI modelini siqishga, datchik maʼlumotini uzatishga, eʼlon qilingan xato bilan arxivlashga.

**Kimga kerak emas:** umumiy maqsadli kalkulyatorga, buxgalteriyaga, 3D grafikaga (u yerda float qirol).

Shuning uchun men shunday taʼrif beraman:

> **Bekzodjon nazariyasi — yangi raqam tizimi emas, bu chegara tilidagi raqam tizimi.** U sonning qanchalik katta ekanini emas, **chegaraga qanchalik yaqin** ekanini birinchi oʻringa qoʻyadi.

## 9.10. Bob xulosasi

- Yettita tizim bilan solishtirildi: float, turgʻun nuqta, posit, LNS, bignum, interval, kvant formati.
- Besh mezon boʻyicha BZT-R **22/25** — birinchi oʻrin; posit 17, float 13.
- Uch mezonda yetakchi, bittasida (diapazon) float ortda qoldiradi.
- Kuchli qoʻllanish: chegara yaqinidagi sonlar va eʼlon qilingan xato bilan siqish.
- Zaif joylar: keng diapazon, apparat standarti, aniq butun sonlar.

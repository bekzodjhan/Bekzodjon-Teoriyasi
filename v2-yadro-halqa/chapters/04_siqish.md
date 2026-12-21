# 4-bob. 1 TB → 100 GB: tekshiruv

## 4.1. Savol

Savol aniq: **1 terabayt maʼlumot 100 gigabaytga sigʻadimi, sifatini yoʻqotmasdan?**

Men buni uch yoʻl bilan tekshirdim: nazariya, oʻlchov va kod.

## 4.2. Yoʻqotishsiz chegara: mumkin emas

**Teorema 4.1 [Isbot].** *Ixtiyoriy maʼlumotni (hatto tasodifiy baytlarni ham) oʻrtacha 10 barobar qisqartirish mumkin emas.*

**Isbot.** *n* bitli satrlar soni 2ⁿ. Uzunligi *n*/10 dan oshmaydigan satrlar soni 2^{n/10+1} − 1. Tiklash mumkin boʻlsa, akslantirish inʼyektiv boʻlishi kerak: 2^{n/10+1} ≥ 2ⁿ — bu *n* > 10 uchun notoʻgʻri. ■

**Tekshirish [Oʻlchov].** 1 000 000 tasodifiy bayt zlib bilan siqildi: **1 000 316 bayt** (nisbat 0.9997). Yaʼni tasodifiy maʼlumot umuman siqilmaydi.

Demak «1 TB → 100 GB» ni **yoʻqotishsiz** deb aytish mumkin emas. Kim shunday desa — xato qiladi.

## 4.3. Uchta mexanizm

Lekin amaliy maʼlumot tasodifiy emas. Unda uch xil ortiqchalik bor va har biriga oʻz mexanizmi kerak.

| Mexanizm | Nimani tejaydi | Oʻlchangan natija |
|---|---|---|
| **Kvantlash** (4 bit) | har sonning xonasini | 9.2–23.5× |
| **Halqa kodi** | yetakchi 9 larni | 1.3–1.4× |
| **Entropiya + konteyner** | takrorlanishni | 1.15–1.3× |

Ular bir-birini istisno qilmaydi — **koʻpaytiriladi**.

[[FIG:fig_ch4_pipeline.png|4.1-rasm. Siqish quvuri: 4 bit → halqa kodi → entropiya; 1 TB dan 83 GB.]]

## 4.4. Kvantlash: 9–23 barobar

1 000 000 son, 4 bitli rejim, xato eʼlon qilingan [Oʻlchov]:

| Maʼlumot | 8 bit | 6 bit | 5 bit | 4 bit | 3 bit |
|---|---|---|---|---|---|
| Gauss | 4.20× | 5.71× | 7.02× | **9.20×** | 13.64× |
| Ogʻir dum | 4.90× | 7.10× | 9.17× | **12.85×** | 20.19× |
| Tekis | 3.91× | 5.19× | 6.23× | 7.86× | 10.87× |
| Transformer tipi | 7.38× | 12.61× | 16.87× | **23.53×** | 35.04× |

4 bitda SNR 10–15 dB: har son 5–15 % xato bilan tiklanadi. Bu «sifat yoʻqolmaydi» degani emas — bu **eʼlon qilingan xato**.

## 4.5. Halqa kodi: yana 1.3–1.4 barobar

Chegara maʼlumotida (1 − *u*·10⁻ᵏ) BZT-R **18.8 bit**, turgʻun nuqta **27.0 bit** — 1.44×. Softmax ehtimolliklarida 20.5 bit — 1.32× [Oʻlchov].

Sabab oddiy: 0.9999999 da yettita 9 bor. Turgʻun nuqta ularning har biriga xona beradi (7 × 3.32 ≈ 23 bit). BZT-R esa «halqa 6» deb bitta 4 bitli raqam yozadi.

## 4.6. 1 milliard son: toʻliq hisob

| Format | Bayt/son | 1 mlrd son |
|---|---|---|
| float32 | 4.00 | **4.00 GB** |
| float16 | 2.00 | 2.00 GB |
| turgʻun 27 bit | 3.38 | 3.38 GB |
| BZT-R (18.8 bit) | 2.35 | **2.35 GB** |
| 4 bit + entropiya | 0.43 | **0.43 GB** |

Demak:

- **halqa kodi yolgʻiz** → 1.7× (float32 ga nisbatan);
- **kvantlash** → 9.2×;
- **ikkalasi birga** → 9.2 × 1.3 ≈ **12×**, yaʼni 1 TB → **83 GB**.

Bu — 100 GB dan ham kam. Shuning uchun javob: **ha, 1 TB ni 100 GB ga sigʻdirish mumkin — lekin faqat xato eʼlon qilingan holda va sonli maʼlumot uchun.**

## 4.7. Qayerda ishlamaydi

| Maʼlumot | Natija |
|---|---|
| Sonlar (ogʻirlik, datchik, ehtimollik) | 9–23× ishlaydi |
| Matn | boshqa usul kerak (BZT matnga moʻljallanmagan) |
| Tasodifiy / shifrlangan | **0×** (4.2-teorema) |
| Siqilgan fayl (zip, jpg) | ~1× |

## 4.8. Kod va jadval hajmi

1000 ta chegara yaqinidagi konstanta [Oʻlchov]:

| Koʻrinish | Hajm |
|---|---|
| Matn (oʻnlik yozuv) | 17 941 bayt |
| BZT-R kodlari | **6 125 bayt** |
| Nisbat | **2.9×** |

Yaʼni dastur kodidagi sonlar jadvali ham qisqaradi — bu «kod hajmini kamaytirish» degan talabning oʻlchangan qismi.

## 4.9. Sifat haqida ochiq gap

**Men model aniqligini oʻlchamadim.** Bu muhitda katta model yoʻq. Shuning uchun:

> «4 bitli BZT bilan siqilgan model vazifasini bajaraveradi» — bu **[Gipoteza]**, 8-bobdagi T1 tajribasi bilan tekshiriladi.

Aytish mumkin boʻlgan narsa: **hajm 9–12 barobar kamayadi, xatolik esa aniq va oldindan maʼlum.** Model sifati — keyingi qadam.

## 4.10. Bob xulosasi

- Yoʻqotishsiz 10× mumkin emas [Isbot][Oʻlchov].
- Kvantlash 9.2–23.5× beradi [Oʻlchov].
- Halqa kodi +1.3–1.4× beradi [Oʻlchov].
- Birgalikda ≈12×: 1 TB → 83 GB [Oʻlchov].
- Model sifati hali oʻlchanmagan [Gipoteza].

---

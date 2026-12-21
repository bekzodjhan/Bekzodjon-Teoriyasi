# 8-bob. Institut sinovi

## 8.1. Nima uchun

Nazariyani muallifning oʻzi tekshirsa, u nazariya emas — daʼvo boʻlib qoladi. Shuning uchun yettita tajriba, har biriga **oldindan yozilgan mezon**.

Mezon natijadan keyin oʻzgartirilmaydi. Bu — nazariyani himoya qiladigan yagona yoʻl.

## 8.2. Tajribalar

| № | Tajriba | Nima tekshiriladi | Mezon | Resurs |
|---|---|---|---|---|
| T1 | Modelni siqish | 4 bitli BZT modelda ishlaydimi | ≥ 8× hajm, aniqlik −2 pp | 1 GPU, 1 kun |
| T2 | Datchik maʼlumoti | BZT-R float32 dan tejamkormi | ≥ 25 % kam bayt, xato ≤ 5·10⁻⁷ | 1 kompyuter, 1 kun |
| T3 | Tezlik | BZT-R float32 dan tezmi | ≥ 1.2× tez boʻlsa tasdiqlanadi | 1 kompyuter, 2 kun |
| T4 | Kvant natijalari | konteyner foydalimi | ≥ 20 % kam bayt, aniqlik oʻqiladi | kvant navbati, 3 kun |
| T5 | Siferblat | odam halqani oʻqiy oladimi | xato ≥ 95 % aniqlanadi | 30 koʻngilli, 1 hafta |
| T6 | Kod hajmi | real loyihada satr kamayadimi | ≥ 20 % kam satr | 2 hafta |
| T7 | 1 TB sinov | 1 TB → ≤100 GB, sifat bilan | ≥ 10×, xato eʼlon qilingan | 2 TB disk, 3 kun |

[[FIG:fig_ch8_plan.png|8.1-rasm. T1–T7 tajribalari va ularning davomiyligi.]]

## 8.3. T1 — modelni siqish

**Usul.** 1–3 mlrd parametrli ochiq model. Ogʻirliklar 256 talik bloklarga boʻlinadi, 4 bitga kvantlanadi, blok masshtabi BZT-R bilan yoziladi. Model MMLU yoki GLUE da tekshiriladi.

**Mezon.** Hajm ≥ 8× kam **va** aniqlik 2 foiz punktdan koʻp tushmaydi.

**Nima uchun eng muhim.** 4-bobdagi 12× daʼvo aynan shu yerda sinovdan oʻtadi.

## 8.4. T2 — datchik maʼlumoti

**Usul.** 10⁸ ta yozuv (harorat, bosim, masofa) float32 va BZT-R da saqlanadi.

**Mezon.** ≥ 25 % kam bayt **va** har bir qiymat xatosi eʼlon qilingan chegaradan oshmaydi.

**Qoʻshimcha.** Birlik maydoni: harorat va bosim bir faylda aralashsa, ajratiladimi.

## 8.5. T3 — tezlik

**Usul.** Bir xil 10⁸ son: (a) float32 massiv, (b) BZT-R massiv. Qoʻshish, solishtirish, yigʻindi — C++ da, bir xil protsessorda.

**Mezon.** ≥ 1.2× tez boʻlsa — tasdiqlanadi. Aks holda rad etiladi.

**Kutilma [Gipoteza].** Solishtirish tezroq boʻladi (butun son), qoʻshish esa sekinroq boʻlishi mumkin (normallashtirish). Umumiy natija oldindan aytilmaydi.

## 8.6. T4 — kvant natijalari

**Usul.** 27 kubitli qurilmada 5 sxema (Bell, GHZ, QFT-4, VQE-4, tasodifiy). Natijalar uch xil saqlanadi: JSON+float64, ikkilik, BZT-R konteyneri.

**Mezon.** ≥ 20 % kam bayt **va** aniqlik fayldan bevosita oʻqiladi.

## 8.7. T5 — siferblatni odam oʻqishi

**Usul.** 30 koʻngilli, 20 ta son ikki koʻrinishda (oddiy va halqali). Oʻqish vaqti va xatolar oʻlchanadi; keyin ataylab buzilgan 10 ta kod beriladi.

**Mezon.** Buzilganlarning ≥ 95 % aniqlanadi **va** vaqt 1.5 barobardan koʻp farq qilmaydi.

## 8.8. T6 — kod hajmi

**Usul.** Bitta real loyiha (masalan, fizika simulyatori) ikki variantda yoziladi: float64 va BZT-R. Satrlar, shartli bloklar, testlar soni solishtiriladi.

**Mezon.** ≥ 20 % kam satr **va** testlar soni kamaymaydi.

## 8.9. T7 — 1 TB sinov

**Usul.** 1 TB real maʼlumot (model ogʻirliklari yoki datchik arxivi). BZT quvuri qoʻllanadi: 4 bit + halqa + entropiya. Natija hajmi va xatosi oʻlchanadi.

**Mezon.** ≤ 100 GB **va** xato eʼlon qilingan chegarada **va** vazifa sifati saqlanadi (model boʻlsa — aniqlik, datchik boʻlsa — signal).

Bu — butun kitobning yakuniy sinovi.

## 8.10. Institutga nima beriladi

- Kitob (PDF + DOCX), kod (`bzt3/`), testlar, oʻlchov fayllari (`bzt3_results.json`, `bzt2_results.json`).
- Har bir tajriba uchun skript va maʼlumot formati.
- Eʼlon rejasi: T1–T2 ijobiy chiqsa — maqola; T3 rad etilsa — bu ham natija.

## 8.11. Bob xulosasi

- Yettita tajriba, yettita oldindan yozilgan mezon [Gʻoya].
- T7 — yakuniy sinov: 1 TB → 100 GB, sifat bilan.
- Rad etilgan natija ham natija.

---

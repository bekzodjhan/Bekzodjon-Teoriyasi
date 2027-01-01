# 6-nashr — «Yagona jild» (2026)

Oltinchi nashr: 1–5 nashrlarning to'liq jamlanmasi bitta kitobda, yonida kod va
test arxivlari. 181 sahifa, o'zbek tilida.

## Fayllar

| Fayl | Hajm | Nima |
|---|---|---|
| [`kitob/Bekzodjon_Theory_6_Nashr_Yagona_Kitob.pdf`](kitob/Bekzodjon_Theory_6_Nashr_Yagona_Kitob.pdf) | 5.2 MB | kitob, 181 sahifa |
| [`tekshiruvlar/Bekzodjon_Theory_6_Nashr_TOliq_Paket.zip`](tekshiruvlar/Bekzodjon_Theory_6_Nashr_TOliq_Paket.zip) | 9.4 MB | to'liq paket |

Release: [v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0)

## ZIP ichida

```
MANIFEST.txt                         paket tarkibi va izohi
TEST_NATIJALARI.txt                  qayta bajarilgan testlar hisoboti
Bekzodjon_Theory_6_Nashr_Yagona_Kitob.pdf
ASL_KOD_VA_TEST_ARXIVLARI/
  Bekzodjon_Theory_5_0_UZ.zip        5-nashr: kitob + kod
  Kitob_Bekzodjon_5_nashr.zip        5-nashr kitob to'plami
  Tekshiruv_Bekzodjon_5_nashr.zip    5-nashr tekshiruvlari
  Bekzodjon_Theory_4_0_Updated.zip   4-nashr kodi
  BHK_kod_va_sinovlar.zip            4-nashr audit arxivi
```

## Testlar

| To'plam | Natija |
|---|---|
| 5.0 core | 13 / 13 PASS (0.28 s) |
| 4.0 codec + QHCP | 14 / 14 PASS (0.08 s) |
| Jami | **27 PASS** |

Bu faqat ko'rsatilgan test fayllari uchun. Formal verifikatsiya, mustaqil peer
review, real HPC cluster va haqiqiy QPU sinovi bajarilmagan.

## Kitobning asosiy yangiliklari

- **BZT-R32** — ishor biti «tomon» bayrog'i bo'ldi: pastki yarim float32 bilan bir
  xil, yuqori yarim `1` ga yaqin sonlarni aniq saqlaydi (`|d̂ − d| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶)).
- **BZT-F** — ixtiyoriy butun oraliq uchun frame-of-reference formati.
- Halol benchmark protokoli, Neyro-BZT tanqidi va tuzatish rejasi, 90 kunlik
  yo'l xaritasi.

## Eslatma

Har qayta yuklangan PDF git tarixida to'liq nusxa bo'lib qoladi. Yangi variant
chiqsa — yangi release (`v6.1`) ochib, asset sifatida qo'shish afzal.

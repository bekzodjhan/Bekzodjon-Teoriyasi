# Audit hisoboti — 5-nashr

Bu hujjat to‘rtinchi nashr (4.0) ustida o‘tkazilgan tekshiruvning natijasi.
Har bir band uchun hukm aniq: **saqlandi**, **tuzatildi** yoki **rad etildi**.

---

## 1. Usul

1. 4.0 paketi `audit_v4/` ga ko‘chirildi va o‘z testlari bilan ishga tushirildi.
2. Har bir da’vo uch matematik vosita bilan tekshirildi: sanash (kodlar soni),
   yaxlitlash qoidalari (IEEE 754) va o‘lchov (skript).
3. Natija `exp/run_all.py` -> `out/results5.json` ga yozildi.
4. Kitobdagi har bir raqam shu fayldan olinadi — qo‘lda kiritilgan raqam yo‘q.

## 2. 4.0 testlari

| To‘plam | Natija |
|---------|--------|
| `test_bzt_qhcp.py` | 6/6 o‘tdi |
| `test_codecs.py` | 8/8 o‘tdi |
| `bzt_gns.py` | o‘tdi (10³⁰⁰, 2²⁰⁴⁸, 500 xossa testi) |

Ya’ni 4.0 kodi buzilmagan. Muammo kodda emas, da’volarda edi.

## 3. Rad etilgan da’volar

| Da’vo | Sabab | Hukm |
|-------|-------|------|
| Universal siqish | Shennon chegarasi; tasodifiy baytlar 1.0003× | rad |
| 1 TB → 83 GB | faqat kvantlash bilan va faqat silliq ma’lumotda | qisman |
| 27 bit → 13 bit | 13 bit = 8 192 qiymat | imkonsiz |
| float32 dan tez | yig‘indi sekinroq, taqqoslash teng | rad |
| Geometriya tezlashtiradi | biyeksiya entropiyani o‘zgartirmaydi | rad |
| Hech qachon xato yo‘q | chegara 2⁻²⁴ | rad |
| Kvant tezlashtirishi | sinalmagan | tekshirilmagan |
| 10¹⁰⁰⁰⁰ sonlar | tana rejimida 10⁻³⁵ yo‘qoladi | rad |
| Superkompyuterda sinalgan | lokal o‘lchov | rad |
| Yangi sanoq sistemasi | arifmetika o‘zgarmaydi | rad |

## 4. Tuzatilgan xatolar

| Xato (4.0 da) | To‘g‘ri |
|---------------|---------|
| «1 − 10⁻⁶ uchun 19 bit» | 20 bit: 2⁻¹⁹ = 1.9·10⁻⁶ > 10⁻⁶ |
| «Halqa raqami bo‘yicha tartiblash» | 999 986 / 1 000 000 juftlikda raqam teng |
| «Halqa mantissasi 20 bit» | 6 xona uchun 20 bit, 5 xona uchun 17 bit |
| Yagona tomonlama halqa | ikki tomonlama yozuv (2-bob) |
| Chegara 0.9 | chegara 0.5 (I4) |

## 5. Yangi natijalar (5.0)

| № | Natija | Turi |
|---|--------|------|
| 1 | Ikki tomonlama yozuv, belgi biti hisobiga | konstruksiya |
| 2 | I2: \|d̂ − d\| ≤ 2⁻²⁴·d | isbot |
| 3 | I4: optimal chegara 0.5 | isbot |
| 4 | I5: qo‘shimcha bit yo‘q | isbot |
| 5 | I11: d < 2⁻²⁹ da aynan tiklash | isbot + o‘lchov |
| 6 | I12: fixed32 bilan kesishish d = 2⁻⁹ | isbot |
| 7 | 64-bitli kalit 2⁻⁶⁴ ni ajratadi | o‘lchov |
| 8 | Packer 18× tez | o‘lchov |
| 9 | BZT-F blokli rejimi 2× yutadi | o‘lchov |
| 10 | Olti fan misoli | o‘lchov |

## 6. O‘zgarmagan narsalar

- Halqa ta’rifi (H_k) va o‘nlik g‘oyasi.
- Tartib kalitining 32-bitli shakli.
- 30-bitli packing va uning 6.25% tejashi.
- QR sig‘imi haqidagi hisob (oldingi nashr, o‘zgarishsiz).

## 7. Nima hali tekshirilmagan

1. Haqiqiy model og‘irliklari va datchik ma’lumotlari.
2. Boshqa apparat (ARM, GPU).
3. 1 TB hajm.
4. Kvant qurilmasi.
5. Odam o‘qishi (glif) — etik ruxsat kerak.

Bu bandlar kitobning 16-bobida jadval shaklida berilgan.

## 8. Xulosa

4.0 nazariyasi buzilmagan, lekin uning da’volarining yarmi noto‘g‘ri edi.
5.0 shu da’volarni tozaladi va o‘rniga isbotlanadigan, o‘lchanadigan natijalar
qo‘ydi. Nazariyaning haqiqiy yuki endi uchta narsa: ikki tomonlama yozuv,
isbotlangan xato chegarasi va tartib kaliti.

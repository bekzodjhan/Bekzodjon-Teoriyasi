# BZT-2L — haqiqiy kosmik telemetriya uchun ikki qatlamli kodek

**Xudoyberdiyev Bekzodjon Xamroqul o'g'li** · 2026-12 · MIT · [english version](README.md)

BZT-2L suzuvchi nuqtali telemetriya oqimlarini — orbita holat vektorlari, quyosh shamoli
o'lchovlari, orientatsiya kvaternionlari — **e'lon qilingan maksimal nisbiy xato** bilan
siqadi. Bu yo'qotishsiz kodek emas va tezlikda ZFP dan ustunman deb da'vo qilmaydi. U
**nisbatda** yutadi, va bu papkada ishlamagan har bir g'oya ham, ishlagani kabi sinchiklab
yozib qo'yilgan.

---

## 1. Aslida nima o'lchangan

Quyidagi har bir raqam shu papkadagi skript tomonidan, haqiqiy ma'lumotda olingan va
`results/` ichida JSON bo'lib yotibdi. Taxmin yo'q.

| Manba | Ma'lumot | Qayerdan |
|---|---|---|
| ISS, GOES-16 | holat va tezlik, 24 soat | SatNOGS TLE + SGP4 |
| Oy, Parker Solar Probe, Voyager 1 | holat va tezlik | JPL Horizons |
| Parker 2024, Oy 2024 | bir yil, 1 soat qadam | JPL Horizons |
| Voyager 1 2015–2025 | o'n yil, 1 kun qadam | JPL Horizons |
| OMNI2 2015–2024 | `Bz_GSM`, `N_p`, `V_sw`, `P_dyn`, har birida ~87 000 soatlik namuna | NASA SPDF, o'nta yillik fayl, har birining SHA-256 si |

O'lchov — **belgilangan xato chegarasidagi siqish nisbati**: xom `float64` hajmi
siqilgan oqim hajmiga bo'linadi, bunda tiklash har bir qiymatdan `tolerance × oraliq`
ichida qolishi kafolatlanadi (oraliq har bir kanal uchun alohida). Taqqoslash — xuddi shu
masalani yechadigan **ZFP** (tolerance rejimi) va sodda baza sifatida `float32`.

---

## 2. Asosiy natijalar

### Diapazon: 30 haqiqiy kanal, olti talab

Barcha 30 kanal medianasi (beshta obyektning X, Y, Z, VX, VY, VZ):

| Ruxsat etilgan xato | BZT-2L | ZFP | Ustunlik |
|---|---|---|---|
| 1 % | **19.37×** | 7.31× | 2.65× |
| 0.1 % | **10.77×** | 5.78× | 1.86× |
| 0.01 % | **6.50×** | 4.67× | 1.39× |
| 10⁻⁵ | **4.97×** | 3.78× | 1.32× |
| 10⁻⁶ | **4.01×** | 3.16× | 1.27× |
| 10⁻⁷ | **3.20×** | 2.72× | 1.18× |

**Kesishish yo'q**: har bir talabda ikki qatlamli sxema kichikroq. Talab qat'iylashgan
sari ustunlik torayadi — 10⁻⁷ da eksponent maydoni hal qiluvchi bo'lib qoladi va ikkala
kodek ham o'z formatining tubiga yaqinlashadi.

### Bitta obyekt — bitta konteyner

Bitta obyektning olti kanali umumiy tuzilishga ega. Ularni biriktirib bir marta siqish —
ZFP ga ham xuddi shu imtiyoz berilgan holda (bitta 6×N chaqiruv, har bir kanal o'z
oralig'iga normallangan):

| Obyekt | 1 % BZT (ZFP) | 0.1 % | 0.01 % | Ustunlik 1 % / 0.1 % / 0.01 % |
|---|---|---|---|---|
| ISS | **29.16** (6.69) | 13.61 (5.14) | 7.47 (3.78) | 4.36× / 2.65× / 1.98× |
| GOES-16 | **22.33** (6.91) | 12.26 (5.28) | 7.33 (3.97) | 3.23× / 2.32× / 1.84× |
| Parker | **32.71** (7.60) | 16.32 (5.91) | 9.36 (4.41) | 4.30× / 2.76× / 2.12× |
| Oy | **17.45** (8.11) | 9.82 (6.02) | 6.36 (4.42) | 2.15× / 1.63× / 1.44× |
| Voyager 1 | **41.40** (3.61) | 20.40 (3.11) | 13.05 (2.62) | 11.45× / 6.56× / 4.98× |

Bu — **kodek emas, konteyner** o'zgarishi: kanal-chanal fayllarga nisbatan +22…+67 %.

### O'n yillik quyosh shamoli

60 kunlik namuna quyosh sikli bo'ylab hech narsa demaydi. O'n yillik OMNI2, har bir
kanalda ~87 000 soatlik namuna, 1 % / 0.1 % / 0.01 % (qavsda ZFP):

| Kanal | Namuna | 1 % | 0.1 % | 0.01 % |
|---|---|---|---|---|
| `Bz_GSM` | 87 342 | **13.73** (7.59) | 8.99 (5.60) | 5.73 (4.15) |
| `N_p` | 86 881 | **13.48** (8.26) | 8.04 (5.94) | 5.66 (4.34) |
| `V_sw` | 87 022 | **13.85** (6.02) | 8.48 (4.70) | 5.53 (3.85) |
| `P_dyn` | 87 672 | **18.07** (8.84) | 10.91 (6.25) | 6.89 (4.84) |

Uzunlik bilan **hech narsa yomonlashmaydi**. Uzoq qator ikkala kodek uchun ham 60 kunlik
namunadan *yaxshiroq* siqiladi, chunki o'n yilda takrorlanish ko'proq.

### Uzoq kosmik qatorlar

| Qator | Nuqta | Qadam | 1 % | 0.01 % | 10⁻⁶ |
|---|---|---|---|---|---|
| Parker 2024 | 8 785 | 1 soat | **25.69** (7.77) | 7.81 (4.74) | 4.50 (3.19) |
| Oy 2024 | 8 785 | 1 soat | **17.84** (7.12) | 6.16 (4.61) | 3.89 (3.06) |
| Voyager 1 2015–2025 | 3 654 | 1 kun | **66.44** (6.21) | 38.06 (4.08) | 10.65 (3.17) |

Voyager raqami haqiqiy, **lekin oson**: kunlik qadamda chuqur kosmos qatori deyarli
chiziqli. U uzunlik foyda berishini ko'rsatish uchun keltirilgan, tipik natija sifatida emas.

### `float32` ga nisbatan

`float32` o'zi olib yuradigan xatoda (oxirgi xonaning yarmi) BZT-2L **`float32` hajmining
0.69× ini** egallaydi — ya'ni bir xil aniqlik uchun medianada **1.45× kichikroq**, ustiga
xato chegarada qoladi, drift qilmaydi.

---

## 3. Qanday ishlaydi

1. Oqim bloklarga bo'linadi (512 … 16 384 qiymat, qidiruv tanlaydi).
2. Har bir blok uchun `lo` va `hi` saqlanadi. Har bir qiymat `d ∈ [0, 1]` ga — **yaqinroq**
   chekkagacha bo'lgan masofaga — o'giriladi.
3. `d` 5-bitli eksponent maydoni orqali kodlanadi: `k` muhim bit, `k − 1` mantissa biti.
   Chekkadagi qiymat aniq; taxirlik chekkadagi qiymatni oraliqning 2⁻³² qismiga qotiradi.
4. Bitta yon bit qiymat qaysi chekkadan kelganini aytadi.
5. Natija bit-tekislik tartibida aralashtirilib, LZMA (yoki brotli, yoki zlib) ga beriladi.
6. Qoldiq qatlami taxirlik ruxsat berganidan ko'proq aniqlik talab qiladigan kam sonli
   qiymatlarni tuzatadi.
7. `encode_best` blok va bit soni bo'yicha bisection qilib, talabni eng kichik oqim bilan
   qondiradi — 37 bitgacha; undan yuqorida taxirlikning aniqlik tubi qo'shimcha bitni
   ma'nosiz qiladi.

`native/` dagi C kernel Python inkoderi bilan **bayt-bayt bir xil** (ikkisi ham 5 596 578
bayt) va to'rt oqimda 224 MB/s kodlaydi, 347 MB/s dekodlaydi. **ZFP baribir tezroq**
(294 MB/s) — biz nisbatda yutamiz, tezlikda emas, va shuni ochiq yozamiz.

---

## 4. Rad etilgan g'oyalar — va ularni o'ldirgan o'lchov

Bu bo'lim qolgan hamma narsaga ishonch beradi.

| G'oya | Nega to'g'ri ko'ringan | O'lchov nima dedi |
|---|---|---|
| 4 yoki 8 segmentga bo'lish | nostatsionar ma'lumot mahalliy oraliq xohlaydi | 4 segment 6.71×, bitta blok 10.32× — **rad** |
| 8-bitli baza | keng baza qat'iy talabda 9-bitlidan yaxshi bo'lishi kerak | 5.15× vs 7.16× — **rad** |
| 6-bitli eksponent maydoni | 2⁻³² to'sig'i chegara bo'lib ko'rindi | har bir qiymatga +1 bit, hajm o'zgarmadi — **rad** |
| Eksponentni alohida oqim qilish | "eksponent deyarli doimiy, run-length qil" | u bazaning **eng katta** qismi (3384 dan 2964 bayt); ajratish 0.8–39 % yomonroq — **rad** |
| Sintetik slew profili | real slew ma'lumoti yo'q edi, qator kerak edi | 250× berdi — bu faqat LZMA bo'lak-bo'lak doimiy signalni yaxshi ko'rishini isbotlaydi — **o'chirildi, chop etilmadi** |
| Qat'iy talabda "kesishish" | v1.5 kodi 10⁻⁴ da yutqazardi | bu kodek xossasi emas, **qidiruv cheklovi** (18-bit cap) edi — tuzatildi |

Bundan tashqari, bit hisobi o'z kodekimizdagi **ikkita haqiqiy nuqsonni** topdi va ular
tuzatildi: `frexp(0)` tufayli blok min/maks noto'g'ri kodlanishi va carry yo'nalishi xatosi
(`d = 0.4995 → 0.125`).

To'liq yozuv, xatolar bilan birga: [`../docs/en/BZT_X_AUDIT.md`](../docs/en/BZT_X_AUDIT.md).

---

## 5. Hali nima yetishmaydi

* **Real slew orientatsiyasi.** Bizda manevrli attitude telemetriyasi yo'q. LRO CK kerneli
  yuklandi va haqiqiyligi tasdiqlandi (|q| = 1), lekin rasmiy o'quvchi `SCLK_DATA_TYPE_85`
  ni talab qiladi, NAIF ning LRO papkasida esa u yo'q. **Slew haqida da'vo yo'q** —
  whitepaper §6.15.
* **Tezlik.** Python yo'li 32 MB/s; C kernel faqat bir kanalli.
* **Konteyner o'zgarishi** — tavsiya, formatga hali kiritilmagan.
* **Oqimli va qismli dekod yo'q**: oqim butun holda tiklanadi.

---

## 6. Qayta o'lchash

```bash
pip install numpy matplotlib reportlab pytest numcodecs zfpy zstandard brotli sgp4

python3 -m pytest bztx/tests -q          # 38 test, < 2 s
python3 -m bztx.run_all                  # barcha tajribalar, ~7 daqiqa
python3 -m bztx.orbital                  # ISS / GOES-16 / Oy / Parker / Voyager
python3 -m bztx.orbital_long             # bir yil va o'n yil
python3 -m bztx.omni_long                # o'n yillik OMNI2 (bir marta ~110 MB yuklaydi)
python3 -m bztx.backend_envelope         # backendlar va ko'p kanalli konteyner
python3 -m bztx.bitplanes                # eksponent nega alohida oqim emas
python3 -m bztx.mission                  # real holat vektorlaridan LVLH kvaternionlari
```

`results/` shu buyruqlar yozadigan papka va u repoga qo'shilgan — ya'ni hujjatdagi raqamni
kod bergan raqam bilan `git diff` qilib tekshirish mumkin.

---

## 7. Tuzilish

```
bztx/
  twolayer.py        kodek: encode, decode, encode_best, taxirlik tubi
  bitacct.py         bit hisobi — oqim baza/qoldiq/sarlavhaga qanday bo'linadi
  orbital.py         Horizons va TLE yuklagichlari, real holat vektorlari
  orbital_long.py    bir yillik va o'n yillik qatorlar
  omni_long.py       o'n yillik OMNI2, har bir xom faylning SHA-256 si bilan
  mission.py         real holat vektorlaridan LVLH kvaternionlari va bo'shliqlar
  realdat.py         real kosmik kanallar bo'yicha diapazon
  block_search.py    blok va bit qidiruvi xatti-harakati
  bitplanes.py       eksponent oqimi tajribasi (rad etilgan)
  backends.py        beshta entropiya backendini bir xil oqimlarda
  backend_envelope.py  backend bo'yicha diapazon, ko'p kanalli konteyner
  native/            C kernel, Python bilan bayt-bayt bir xil
  tests/             38 test
  results/           yuqoridagi har bir raqam, JSON ko'rinishida
docs/en/             whitepaper, audit, matematik tekshiruv, takliflar, prior art, PDF
data/                faqat kichik ma'lumot: OMNI2 npz, Horizons provenance, kernel manifest
```

---

## 8. Iqtibos

```bibtex
@misc{bztx2026,
  author = {Xudoyberdiyev, Bekzodjon Xamroqul o'g'li},
  title  = {BZT-2L: a two-layer taper codec for real spacecraft telemetry},
  year   = {2026},
  note   = {Verified against ZFP on 30 real channels, ten years of OMNI2 and
            year/decade Horizons series},
  url    = {https://github.com/bekzodjhan/Bekzodjon-Teoriyasi}
}
```

MIT litsenziyasi. E'tiroz va qarshi misollar kutamiz — bu kodek ZFP dan yutqazadigan oqim
biz uchun yana bitta tasdiqdan ko'ra foydaliroq.

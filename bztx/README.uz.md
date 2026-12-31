# BZT-2L — haqiqiy kosmik telemetriya uchun ikki qatlamli kodek

**Xudoyberdiyev Bekzodjon Xamroqul o'g'li** · 2026-12 · MIT · **v2.0** · [english](README.md)

BZT-2L suzuvchi nuqtali telemetriyani — orbita holat vektorlari, quyosh shamoli
o'lchovlari, orientatsiya kvaternionlari — **e'lon qilingan maksimal nisbiy xato** bilan
siqadi. Bu yo'qotishsiz kodek emas va tezlikda ZFP dan ustun emas. U **nisbatda** yutadi,
va bu papkada ishlamagan har bir g'oya ishlagani kabi sinchiklab yozib qo'yilgan.

> **Holat bir qatorda:** kodek, konteyner va raqamlar tayyor; bitta band (real slew
> orientatsiyasi) **yopilgan**, chunki ochiq o'quvchi yo'q; bu repoda o'lchanganidan
> ortiq hech narsa da'vo qilinmaydi.

---

> **Tuzatish (2026-12-27).** Quyida faqat ZFP bilan solishtirilgan. SZ3 va BZT-P bu ma'lumotni yaxshiroq siqadi: [hisobot](../docs/HISOBOT_2026-12-27.md).

## 1. Aslida nima o'lchangan

Quyidagi har bir raqam shu papkadagi skript tomonidan, haqiqiy ma'lumotda olinadi va
`results/` ichida JSON bo'lib saqlanadi. Taxmin yo'q.

| Manba | Ma'lumot | Qayerdan |
|---|---|---|
| ISS, GOES-16 | holat va tezlik, 24 soat | SatNOGS TLE + SGP4 |
| Oy, Parker Solar Probe, Voyager 1 | holat va tezlik | JPL Horizons |
| Parker 2024, Oy 2024 | bir yil, 1 soat qadam | JPL Horizons |
| Voyager 1 2015–2025 | o'n yil, 1 kun qadam | JPL Horizons |
| OMNI2 2015–2024 | `Bz_GSM`, `N_p`, `V_sw`, `P_dyn`, har birida ~87 000 soatlik namuna | NASA SPDF, o'nta yillik fayl, har birining SHA-256 si |

O'lchov — **belgilangan xato chegarasidagi siqish nisbati**: xom `float64` hajmi siqilgan
hajmga bo'linadi, bunda har bir tiklangan qiymat `talab × oraliq` ichida qolishi shart
(oraliq har bir kanal uchun alohida). Taqqoslash — xuddi shu masalani yechadigan **ZFP**
(tolerance rejimi); `float32` — sodda baza.

---

## 2. Natijalar

### 2.1 Diapazon — 30 haqiqiy kanal, olti talab

Barcha 30 kanal medianasi (beshta obyektning X, Y, Z, VX, VY, VZ).

**Raqamdan oldin protokolni o'qing.** BZT-2L — transformatsiya: quyidagi barcha nisbatlar
uning chiqishini LZMA-6 dan o'tkazadi. ZFP — to'liq kodek, shuning uchun adolatli taqqoslash
ZFP ga ham xuddi shu backendni beradi. *E'lon qilingan ustunlik* — o'ralgan BZT ni **xom**
ZFP bilan taqqoslagan tarixiy raqam; *simmetrik ustunlik* — iqtibos qilinadigan raqam.
Ikkalasini `python3 -m bztx.backend_envelope` o'lchaydi, jadvalni
`python3 -m bztx.render_tables` yozadi.

<!-- table:envelope begin -->
| Allowed error | BZT-2L | ZFP (raw) | published lead | ZFP + LZMA-6 | symmetric lead | per channel: wins, median (worst) |
|---|---|---|---|---|---|---|
| 1 % | **19.37×** | 7.31× | 2.65× | 12.55× | **1.54×** | 30/30, 1.47× (1.04×) |
| 0.1 % | **10.77×** | 5.78× | 1.86× | 8.31× | **1.30×** | 30/30, 1.26× (1.10×) |
| 0.01 % | **6.50×** | 4.67× | 1.39× | 5.96× | **1.09×** | 27/30, 1.07× (0.89×) |
| 10⁻⁵ | **4.97×** | 3.78× | 1.32× | 4.42× | **1.12×** | 25/30, 1.08× (0.95×) |
| 10⁻⁶ | **4.01×** | 3.16× | 1.27× | 3.51× | **1.14×** | 28/30, 1.08× (0.97×) |
| 10⁻⁷ | **3.20×** | 2.72× | 1.18× | 2.95× | **1.09×** | 25/30, 1.04× (0.94×) |
<!-- table:envelope end -->

**Ikkala protokolda ham kesishish yo'q**: har bir talabda ikki qatlamli sxema kichikroq.
Talab qat'iylashgan sari ustunlik torayadi, chunki 10⁻⁷ da ikkala kodek ham o'z formatining
tubiga yaqin. 1 % da 2.65× — xom ZFP ga qarshi; ZFP ga ham entropiya bosqichi berilganda
**1.54×** qoladi.

Oxirgi ustun — taqrizchi so'raydigan raqam. Nisbatlar medianasi medianalar nisbati emas: 1 % da
BZT-2L **30 kanalning 30 tasida** kichikroq, kanal bo'yicha mediana **1.47×**, **eng yomon kanal
ham 1.04× bilan yutadi** (belgi testi p = 2 × 10⁻⁹). 0.1 % da ham 30/30. 0.01 % va undan pastda
30 dan 25–28 tasida yutadi, eng yomon kanal 11 % gacha yutqazadi — da'vo shu yerda tugaydi va
bu izohda emas, shu yerda yozilgan.

### 2.2 Obyekt konteyneri — v2.0 da **kodda**

Bitta obyektning olti kanali umumiy tuzilishga ega, shuning uchun ular **birga**, bitta
faylga siqiladi (`bztx/container.py`). Chiqarilgan yo'l bo'yicha o'lchandi, har bir kodek uchun eng yaxshi backend bilan; qavsda
ZFP ning 6×N chaqiruvi (har bir kanal o'z oralig'iga normallangan) **o'sha backendda**
o'ralgan — ya'ni yuqoridagi simmetrik protokol:

<!-- table:container begin -->
| Object | 1 % BZT (ZFP) | 0.1 % BZT (ZFP) | 0.01 % BZT (ZFP) | lead at 1 % / 0.1 % / 0.01 % |
|---|---|---|---|---|
| ISS | 29.19 (13.04) | 13.70 (8.71) | 7.48 (5.59) | 2.24× | 1.57× | 1.34× |
| GOES16 | 20.97 (11.42) | 11.83 (7.90) | 7.19 (5.57) | 1.84× | 1.50× | 1.29× |
| Parker | 31.10 (17.62) | 15.85 (10.94) | 9.21 (7.13) | 1.77× | 1.45× | 1.29× |
| Moon | 16.50 (12.00) | 9.57 (8.19) | 6.24 (5.69) | 1.37× | 1.17× | 1.10× |
| Voyager1 | 36.72 (15.37) | 19.33 (8.94) | 12.55 (6.15) | 2.39× | 2.16× | 2.04× |
<!-- table:container end -->

Bu raqamlar sof tajribadan ±2 % ichida, chunki **konteynerning o'z JSON sarlavhasi ham
siqilgan oqim ichida** — o'z-o'zini tavsiflovchi faylning halol narxi. Format o'zini
tekshiradi: inkod har bir kanalni qayta o'qib, chegara buzilsa xato ko'taradi; dekod
notanish magic, noma'lum versiya, kesilgan payload yoki kanal soni mos kelmasa rad etadi.

```bash
python3 -m bztx.container encode data/orbital/ISS.npz -o iss.bzto --tol 1e-2
python3 -m bztx.container decode iss.bzto -o iss.npz
```

### 2.3 O'n yillik quyosh shamoli

60 kunlik namuna quyosh sikli bo'ylab hech narsa demaydi. O'n yillik OMNI2, har bir kanalda
~87 000 soatlik namuna, 1 % / 0.1 % / 0.01 % (qavsda ZFP):

| Kanal | Namuna | 1 % | 0.1 % | 0.01 % |
|---|---|---|---|---|
| `Bz_GSM` | 87 342 | **13.73** (7.59) | 8.99 (5.60) | 5.73 (4.15) |
| `N_p` | 86 881 | **13.48** (8.26) | 8.04 (5.94) | 5.66 (4.34) |
| `V_sw` | 87 022 | **13.85** (6.02) | 8.48 (4.70) | 5.53 (3.85) |
| `P_dyn` | 87 672 | **18.07** (8.84) | 10.91 (6.25) | 6.89 (4.84) |

Uzunlik bilan hech narsa yomonlashmaydi; uzoq qator ikkala kodek uchun ham qisqasidan
*yaxshiroq* siqiladi, chunki o'n yilda takrorlanish ko'proq.

### 2.4 Uzoq kosmik qatorlar

| Qator | Nuqta | Qadam | 1 % | 0.01 % | 10⁻⁶ |
|---|---|---|---|---|---|
| Parker 2024 | 8 785 | 1 soat | **25.69** (7.77) | 7.81 (4.74) | 4.50 (3.19) |
| Oy 2024 | 8 785 | 1 soat | **17.84** (7.12) | 6.16 (4.61) | 3.89 (3.06) |
| Voyager 1 2015–2025 | 3 654 | 1 kun | **66.44** (6.21) | 38.06 (4.08) | 10.65 (3.17) |

Voyager raqami haqiqiy, **lekin oson** — kunlik qadamda chuqur kosmos qatori deyarli
chiziqli. U uzunlik foyda berishini ko'rsatish uchun keltiriladi, hech qachon tipik natija
sifatida emas.

### 2.5 `float32` ga nisbatan

`float32` o'zi olib yuradigan xatoda BZT-2L **uning hajmining 0.69× ini** egallaydi —
bir xil aniqlik uchun medianada 1.45× kichikroq, va drift o'rniga chegara bilan.

### 2.6 Tezlik — ochiq aytilgan

| Yo'l | Kodlash | Dekodlash |
|---|---|---|
| Python | 32 MB/s | 22 MB/s |
| C kernel, 1 oqim | 164 MB/s | 280 MB/s |
| C kernel, 4 oqim | 224 MB/s | 347 MB/s |
| ZFP | **294 MB/s** | 242 MB/s |

C kernel Python bilan bayt-bayt bir xil (ikkisi ham 5 596 578 bayt) va undan 7× tez, lekin
**ZFP baribir bizdan tez**. Biz nisbatda yutamiz, tezlikda emas.

---

## 3. Qanday ishlaydi

1. Oqim bloklarga bo'linadi (512 … 16 384 qiymat, qidiruv tanlaydi).
2. Har bir blok uchun `lo` va `hi` saqlanadi; har bir qiymat `d ∈ [0, 1]` ga — **yaqinroq**
   chekkagacha masofaga — o'giriladi.
3. `d` 5-bitli eksponent maydoni orqali kodlanadi: `k` muhim bit, `k − 1` mantissa biti.
   Chekkadagi qiymat aniq; taxirlik chekkadagi qiymatni oraliqning 2⁻³² qismiga qotiradi.
4. Bitta yon bit qiymat qaysi chekkadan kelganini yozadi.
5. Bit-tekislik tartibida aralashtirilib, LZMA, brotli yoki zlib ga beriladi.
6. Qoldiq qatlami taxirlik ruxsat berganidan ko'proq aniqlik talab qiladigan kam sonli
   qiymatlarni tuzatadi.
7. `encode_best` blok va bit soni bo'yicha bisection qilib, talabni eng kichik oqim bilan
   qondiradi — 37 bitgacha; undan yuqorida taxirlik tubi bitni ma'nosiz qiladi.

Konteyner (`bztx/container.py`) 1–7 qadamlarni bitta obyektning barcha kanallari uchun
o'raydi:

```
"BZTO" | versiya u8 | kanal soni u8 | talab f8 | sarlavha uzunligi u32 | sarlavha JSON | payload
```

`sarlavha` har bir kanalning nomi, namuna soni, oralig'i va oqim uzunligini saqlaydi;
`payload` — oqimlar ketma-ket; hammasi **bir marta** siqiladi.

---

## 4. Rad etilgan g'oyalar — va ularni o'ldirgan o'lchov

Qolgan hamma narsaga ishonch shu bo'limdan keladi.

| G'oya | Nega to'g'ri ko'ringan | O'lchov nima dedi |
|---|---|---|
| 4 yoki 8 segment | nostatsionar ma'lumot mahalliy oraliq xohlaydi | 4 segment 6.71×, bitta blok 10.32× — **rad** |
| 8-bitli baza | keng baza qat'iy talabda 9-bitlidan yaxshi bo'lishi kerak | 5.15× vs 7.16× — **rad** |
| 6-bitli eksponent maydoni | 2⁻³² to'sig'i chegara bo'lib ko'rindi | har bir qiymatga +1 bit, hajm o'sha — **rad** |
| Eksponentni alohida oqim qilish | "eksponent deyarli doimiy, run-length qil" | u bazaning **eng katta** qismi (3384 dan 2964 bayt); ajratish 0.8–39 % yomonroq — **rad** |
| Sintetik slew profili | real slew ma'lumoti yo'q edi, qator kerak edi | 250× berdi — bu faqat LZMA bo'lak-bo'lak doimiy signalni yaxshi ko'rishini isbotlaydi — **o'chirildi, chop etilmadi** |
| Qat'iy talabda "kesishish" | v1.5 10⁻⁴ da yutqazardi | kodek xossasi emas, **qidiruv cheklovi** (18-bit cap) — tuzatildi |

Bundan tashqari bit hisobi o'z kodekimizdagi **ikkita haqiqiy nuqsonni** topdi va ular
tuzatildi: `frexp(0)` tufayli blok min/maks noto'g'ri kodlanishi va carry yo'nalishi xatosi
(`d = 0.4995 → 0.125`).

To'liq yozuv, xatolar bilan: [`../docs/en/BZT_X_AUDIT.md`](../docs/en/BZT_X_AUDIT.md).

---

## 5. Holat

| Yo'nalish | Holat |
|---|---|
| ZFP ga qarshi diapazon, 30 kanal | **bajarildi** — 1 % da simmetrik 1.54× (xom ZFP ga qarshi 2.65×), 1 % dan qattiqroqda 1.09–1.30× |
| O'n yillik OMNI2 | **bajarildi** — 1.38–2.05× |
| Bir yil / o'n yil Horizons qatorlari | **bajarildi** |
| Obyekt konteyneri | **kodda** — `bztx/container.py` + CLI, simmetrik 1.37–2.39× |
| `float32` bilan taqqoslash | **bajarildi** — uning hajmining 0.69× i |
| C kernel | bayt-bayt bir xil; faqat bir kanalli |
| Real slew orientatsiyasi | **yopildi** — ochiq o'quvchi yo'q (quyida) |
| Oqimli / qismli dekod | yo'q |
| Tezlikda ZFP | **biz yutqazamiz** (224 vs 294 MB/s) |

**Attitude bandi nega yopilgan.** Uch sessiya uch yo'lni sinadi: ESA Swarm (host javob
bermadi, arxiv EO Sign-In talab qiladi), GFZ ISDC (ro'yxatga olish devori), NAIF SPICE
(ochiq — LRO CK yuklandi va haqiqiy |q| = 1 kvaternionlar borligi tasdiqlandi, lekin rasmiy
o'quvchi `SCLK_DATA_TYPE_85` ni talab qiladi, NAIF ning LRO papkasida u yo'q, yozuv
uzunligi esa segmentlar bo'ylab 5/7/8). Sintetik profil o'rniga qo'yilmadi. Shuning uchun
maqola slew haqida **hech qanday da'vo ham, taxmin ham qilmaydi**.

---

## 6. Qayta o'lchash

```bash
pip install numpy matplotlib reportlab pytest numcodecs zfpy zstandard brotli sgp4

python3 -m pytest bztx/tests -q          # 41 test, ~3 s
python3 -m bztx.run_all                  # barcha tajribalar, ~7 daqiqa
python3 -m bztx.container bench          # chiqarilgan konteyner yo'li
python3 -m bztx.orbital                  # ISS / GOES-16 / Oy / Parker / Voyager
python3 -m bztx.orbital_long             # bir yil va o'n yil
python3 -m bztx.omni_long                # o'n yillik OMNI2 (~110 MB, bir marta)
python3 -m bztx.backend_envelope         # backendlar va konteyner tajribasi
python3 -m bztx.bitplanes                # eksponent nega alohida oqim emas
python3 -m bztx.mission                  # real holat vektorlaridan LVLH kvaternionlari
```

`results/` shu buyruqlar yozadigan papka va u repoga qo'shilgan — ya'ni bu fayldagi har bir
raqamni kod bergan raqam bilan `git diff` qilib tekshirish mumkin.

---

## 7. Tuzilish

```
bztx/
  twolayer.py         kodek: encode, decode, encode_best, taxirlik tubi
  container.py        bitta obyekt -> bitta siqilgan fayl (BZTO), CLI bilan
  bitacct.py          bit hisobi: baza / qoldiq / sarlavha
  orbital.py          Horizons va TLE yuklagichlari, real holat vektorlari
  orbital_long.py     bir yillik va o'n yillik qatorlar
  omni_long.py        o'n yillik OMNI2, har bir xom faylning SHA-256 si bilan
  mission.py          real holat vektorlaridan LVLH kvaternionlari va bo'shliqlar
  realdat.py          real kosmik kanallar bo'yicha diapazon
  block_search.py     blok va bit qidiruvi xatti-harakati
  bitplanes.py        eksponent oqimi tajribasi (rad etilgan)
  backends.py         beshta entropiya backendini bir xil oqimlarda
  backend_envelope.py backend bo'yicha diapazon, konteyner tajribasi
  native/             C kernel, Python bilan bayt-bayt bir xil
  tests/              41 test
  results/            yuqoridagi har bir raqam, JSON ko'rinishida
docs/en/              whitepaper, audit, matematik tekshiruv, takliflar, prior art, PDF
data/                faqat kichik ma'lumot: OMNI2 npz, Horizons provenance, kernel manifest
```

---

## 8. Iqtibos

```bibtex
@misc{bztx2026,
  author = {Xudoyberdiyev, Bekzodjon Xamroqul o'g'li},
  title  = {BZT-2L: a two-layer taper codec for real spacecraft telemetry},
  year   = {2026},
  note   = {v2.0. Verified against ZFP on 30 real channels, ten years of OMNI2
            and year/decade Horizons series},
  url    = {https://github.com/bekzodjhan/Bekzodjon-Teoriyasi}
}
```

MIT litsenziyasi. Bu kodek ZFP dan yutqazadigan oqim biz uchun yana bitta tasdiqdan
foydaliroq — ma'lumot bilan issue oching.

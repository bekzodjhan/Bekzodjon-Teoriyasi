# Bekzodjon Teoriyasi

> ⚖️ [Tadqiqot qonuni](docs/QONUN.md) · [Arxiv: saboqlar](docs/arxiv-saboqlar/ARXIV.md) · MIT

> 📌 **Joriy holat, isbotlar va strategiya (2026-12-27):** [o'zbekcha](docs/HOLAT_UZ.md) · [PDF](docs/HOLAT_UZ.pdf) · [English](docs/STATUS_EN.md) · [PDF](docs/STATUS_EN.pdf)


[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**Ko'p xonali sonlarni bitta xonaga jamlash nazariyasi va uning ishlaydigan
realizatsiyasi.**

**Tillar / Languages:** **O'zbekcha** · [English](README.en.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [العربية](README.ar.md) · [Türkçe](README.tr.md) · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

> Chet ellik professorlar uchun: yuqoridagi havolalar — bir xil mazmun, bir xil raqamlar.
> Kitobning o'zi o'zbek tilida.

> **Taqrizchilar uchun:** [bir betlik xulosa (PDF)](docs/en/SUMMARY_FOR_PROFESSORS.pdf) ·
> [matematik yadro, ingliz tilida, 12 teorema](docs/en/MATH_CORE_en.md) ·
> [qayerga yuborish va tayyor xatlar](docs/en/OUTREACH.md)

> **Tuzatish (2026-12-27).** Quyidagi ZFP ga nisbatan ustunlik faqat ZFP bilan solishtiruv.
> Kuchliroq raqib SZ3 va BZT-P natijalari BZT-2L dan yaxshi:
> [to'liq hisobot](docs/HISOBOT_2026-12-27.md). «Bitta xona» g'oyasi ko'p sonni bitta
> son o'rniga sig'dirmaydi: 1.9 trillion xil qiymatning **har biriga** 41 bit kerak.

## 📚 Ishlar indeksi — bitta repoda

Har bir yo'nalish o'z papkasida, o'z README si va o'z o'lchovlari bilan. Raqamlar faqat
o'lchangan joyda yozilgan.

| Yo'nalish | Nima | Holat |
|---|---|---|
| [**BZT-2L** — kosmik telemetriya kodeki](bztx/README.uz.md) | ikki qatlamli taxirlik kodeki: bir xil entropiya backendida ZFP dan 1.09–1.54× (xom ZFP ga qarshi 2.65× gacha), obyekt-konteyner 1.37–2.39×, 10 yillik OMNI2 | **v2.0, yakunlangan** |
| [**BZT-R32** — 32-bit format benchmark](bench/README.md) | binary32 / binary64 / posit bilan bir xil savol, bir xil vazifalar | o'lchangan |
| [**BZT-30 / BZT-L / BZT-QHCP**](codecs/README.md) | uchta kichik, bog'liqliksiz kodek | ishlaydi |
| [**BZT-30 HPC**](hpc/README.md) | auditdan o'tgan, race-free, bayt-bayt aniq realizatsiya | ishlaydi |
| [**BZT-R** — yadro va halqalar](v2-yadro-halqa/README.md) | 2-nashr: son = yadro + halqa | nazariya |
| [**6-nashr — «Yagona jild»**](v6-kitob/README.md) | 1–5 nashrlarning to'liq jamlanmasi | kitob |
| [**BZT-GNS**](gns/README.md) | geometrik tarmoq sanoq tizimi, prototip | eksperimental |
| [**impl**](impl/README.md) | sof Python kodek (Termux/Android) | ishlaydi |
| [**Eksperiment protokoli**](experiments/README.md) | har bir natija o'lchangan, takrorlanadigan, hisobotli | qoida |
| [**Nazariya hujjatlari**](docs/) | tushuncha → maqsad → matematik asos → yangi sonlar | hujjat |
| [**Taqrizchi uchun**](docs/en/SUMMARY_FOR_PROFESSORS.pdf) | bir betlik xulosa, matematik yadro (12 teorema) | PDF |

> ### 🔬 BZT-2L — haqiqiy kosmik telemetriya kodeki (2026-12)
>
> Bitta repoda — o'z README si, o'z natijalari, o'z PDF i bilan:
>
> - 📘 [O'zbekcha README](bztx/README.uz.md) · 📗 [English README](bztx/README.md)
> - 📄 [To'liq hisobot, 30 sahifa (PDF)](docs/en/BZT_X_FULL.pdf) ·
>   [audit — rad etilgan g'oyalar ham](docs/en/BZT_X_AUDIT.md)
>
> **v2.0 (yakuniy):** 30 real kosmik kanal, **10 yillik OMNI2** (~87 000 namuna/kanal),
> bir yillik va o'n yillik Horizons qatorlari. 1 % xatoda, ikkala kodekka ham bir xil
> backend berilganda ZFP dan **1.54×** (xom ZFP ga qarshi 2.65×);
> **obyekt-konteyner kodda** (`bztx/container.py`, CLI bilan) — **1.37–2.39×**;
> `float32` hajmining **0.69×** i. Yo'qotgan 6 g'oya ham raqamlari bilan yozilgan.
> Real slew bandi **yopilgan** (ochiq o'quvchi yo'q) — da'vo ham, taxmin ham yo'q.

> ### 🆕 Format benchmark — BZT-R32 vs float32 / float64 / posit (2026-12)
>
> Bitta savol, o'lchangan: **son 1 ga yaqinlashganda 32 bitda nima saqlanib qoladi?**
> 4 format, 3 vazifa (AI ehtimollik qoldig'i, telemetriya, guidance qoldig'i), $0 byudjet,
> hamma raqam qayta ishlab chiqariladi (30 s).
>
> - 📄 [Hisobot, inglizcha + o'zbekcha xulosa (PDF)](docs/en/BZT_R32_BENCHMARK.pdf)
> - 🧪 [Kod va testlar (`bench/`)](bench/README.md) · [barcha raqamlar (JSON)](bench/results/results.json)
>
> Qisqa natija: `1−p = 1.1e-7` da float32 xatosi `5.9e-2`, BZT-R32 `3.7e-9` (1.6e7 marta);
> 1e6 namunali cross-entropy yig'indisida float32 `1.3e-2`, BZT-R32 `1.3e-11`.
> Qayerda yutqazadi ham yozilgan: oddiy softmax va telemetriyada posit32 aniqroq, uzoq
> akkumulyatsiyada BZT-R32 float32 bilan bayt-baytga bir xil.

> ### 🆕 6-nashr — «Yagona jild» (2026)
>
> Oltinchi nashr: 1–5 nashrlarning to'liq jamlanmasi bitta kitobda — 181 sahifa,
> yonida kod va test arxivlari (27 test PASS).
>
> - 📕 [Kitob, 181 sahifa (PDF)](v6-kitob/kitob/Bekzodjon_Theory_6_Nashr_Yagona_Kitob.pdf)
> - 🧪 [To'liq paket (ZIP, 9.4 MB)](v6-kitob/tekshiruvlar/Bekzodjon_Theory_6_Nashr_TOliq_Paket.zip)
> - 📦 [Release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) · [barcha nashrlar](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases)

## Nashrlar

| Nashr | Yil | Nima | Qayerda |
|---|---|---|---|
| **6** | 2026 | «Yagona jild» — 181 sahifa: 1–5 nashr bir kitobda + to'liq paket | [PDF](v6-kitob/kitob/Bekzodjon_Theory_6_Nashr_Yagona_Kitob.pdf) · [ZIP](v6-kitob/tekshiruvlar/Bekzodjon_Theory_6_Nashr_TOliq_Paket.zip) |
| 5 | 2026 | «Yadro va halqa» — 42 sahifa | [Release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | «Yadro va halqalar» (BZT-R) — 49 sahifa | [PDF](v2-yadro-halqa/book/BEKZODJON_THEORY_YADRO.pdf) |
| 1 | 2026 | birinchi nashr: B-son, B-xona, B-token | [`docs/`](docs/) |
> ### 📕 5-nashr — «Yadro va halqa» (2026-12-22, tarixiy)
>
> To‘rtinchi nashr auditdan o‘tdi: 10 da’vo rad etildi, 3 hisoblash xatosi tuzatildi.
> Yozuv **ikki tomonlama** bo‘ldi — qoldiq `d = min(x, 1 − x)`, qo‘shimcha bit kerak emas.
> Optimal chegara **0.5** deb isbotlandi.
>
> - 📕 [Kitob, 42 sahifa (PDF)](v5-yadro-halqa/out/Bekzodjon_Theory_5_nashr.pdf)
> - 💻 [Kod, o‘lchov, testlar](v5-yadro-halqa/README.md) — `core/ring.py`, 13 test, 8 rasm
> - 📊 [Audit](v5-yadro-halqa/docs/AUDIT_5_UZ.md) · [11 savol-javob](v5-yadro-halqa/docs/OCHIQ_SAVOLLAR_UZ.md) · [Protokol](v5-yadro-halqa/docs/PROTOKOL_5_UZ.md)
> - Raqamlar: [`out/results5.json`](v5-yadro-halqa/out/results5.json) — quyidagi
>   tuzatishga qarang.

> ### 🆕 v2 — «Yadro va halqalar» (2026)
>
> Yangi nashr: son = **yadro + halqa**. Markazda `0`, atrofida `0.99 → 0.999 → 0.9999`;
> son `1` ga yetsa — **yangi yadro**. Shakllar alifbosi va «12» lik tizim olib tashlandi.
>
> - 📕 [Kitob, 49 sahifa (PDF)](v2-yadro-halqa/book/BEKZODJON_THEORY_YADRO.pdf)
> - 🖼 [A3 plakat](v2-yadro-halqa/book/BZT_POSTER_A3.pdf) · [PNG](v2-yadro-halqa/images/poster.png)
> - 💻 [Kod va hujjatlar](v2-yadro-halqa/README.md) — `bzt3/ring.py`, testlar, rasmlar, kitob matni
> - 📊 Natijalar: chegara yaqinida aniqlik **21× … 9.4 mln×**, bit **27 → 13**,
>   besh mezon boʻyicha **22/25** (float32 — 13, posit — 17)
>
> Oldingi (v1) materiallar quyida oʻz holida saqlangan.


> G'oya: 10 ta raqamni, 100 tasini, trillionlab xil qiymatdan istalganini bitta «xona» — bitta
> katak, bitta token, bitta indeks — ko'rinishida saqlash. Natijada ma'lumot
> hajmi kamayadi, o'qish va javob berish tezligi oshadi.

Nazariya **o'lchov bilan** tasdiqlangan: nima 2.5x, nima 10x, qayerda fizik
chegara bor — hammasi testlar va benchmark bilan.

## Natijalar

### Mavjud algoritmlar bilan taqqoslash (`0 … 10¹³−1` — ko'pi bilan 13 xona)

| Usul | bayt/yozuv | Tejash | O'qish |
|---|---|---|---|
| text / json | 13.89 | 1.00x | — |
| gzip | 6.72 | 2.07x | — |
| xz | 6.25 | 2.22x | — |
| varint | 6.56 | 2.12x | 893k/s |
| Elias delta | 6.53 | 2.13x | 85k/s |
| Golomb-Rice | 5.62 | 2.47x | 97k/s |
| **B-kodek (bit-pack)** | **5.50** | **2.53x** | **1 394k/s** |

B-kodek eng kichik **va** eng tez o'qiydigan usul. Chegara: 5.40 bayt
(43.2 bit) — biz 44 bitdamiz.

Bitta xona ko'proq — faqat shift o'zgaradi, nisbat emas (`python3 impl/bench.py`, 0-bo'lim):

| Poligon | Matnda | B-kodek | Tejash | Chegara |
|---|---|---|---|---|
| `0 … 10¹³−1` (≤ 13 xona) | 13.89 B | **5.50 B** (44 bit) | 2.53x | 5.40 B (43.19 bit) |
| `0 … 10¹⁴−1` (≤ 14 xona) | 14.89 B | **5.88 B** (47 bit) | 2.53x | 5.81 B (46.51 bit) |

### Struktura bo'lsa — 10x

| Ma'lumot | Matnda | B-kodek | Tejash |
|---|---|---|---|
| Ketma-ket ID | 11.00 | **1.00** | **11.0x** |
| Vaqt belgilari (60 s) | 11.00 | **1.00** | **11.0x** |
| Narxlar (2 xona) | 6.00 | **1.75** | **3.43x** |
| 200k yozuv, 1000 xil qiymat | 10.88 | **1.25** | **8.71x** |
| 10 son → 1 B-son | 108 | **42** | **2.57x** |

### Bitta oyna (1.9 trillion son)

| Ko'rinish | 1 son | 1 TB dagi sonlar |
|---|---|---|
| matn | 13 bayt | 76.9 mlrd |
| bitta katak (8 bayt) | 8 bayt | 125 mlrd |
| **bit-pack (5.125 bayt)** | **5.125 bayt** | **195.1 mlrd** |

`100 000 000 000 .. 1 999 999 999 999` = 1.9·10¹² xil qiymat → **41 bit**.
Bitta 64-bitli katak shunday **9.7 million oynani** manzillaydi.

### Bekzodjon raqamlari: «A+1» yozuvi

| Ma'lumot | Matn | bit-pack | **B-yozuv** | Tejash |
|---|---|---|---|---|
| 10¹⁵ atrofida to'plangan | 16.00 | 6.25 | **2.11** | **7.58x** |
| Uch langar atrofida | 16.00 | 6.38 | **2.87** | **5.58x** |
| Tasodifiy 16 xonali | 16.00 | 6.75 | 8.21 | 1.95x |

`1 000 000 000 000 001` → `A+1` (A = 10¹⁵). Siljishlar ustida hisoblash
**2.74x tez** (0.481 s → 0.176 s), natija aynan bir xil.

### YGÖABT — geometrik son belgisi

![YGÖABT poster](glyph/img/ygoabt_poster.png)

**1 YGÖABT = 1 son = 1 dumaloq belgi.** Radius = daraja (10^k),
burchak = raqam (36° × d). 10 halqa × 10 pozitsiya = **100 katak**;
100 katakdan keyin **quyosh nurlari** qo'shiladi (har daraja — bitta nur).

| Son | Halqa + nur | BZT-30 |
|---|---|---|
| 10 123 456 789 | 10 + 1 | 3.75 bayt |
| 10¹⁵ + 1 | 10 + 6 | 5 nur |

Kod: [`glyph/ygoabt.py`](glyph/ygoabt.py) · Poster:
[`glyph/poster.py`](glyph/poster.py) · Spetsifikatsiya:
[`docs/16`](docs/16-ygoabt.md) · 22 test.

### Mustaqil ekspertiza: BZT 1.0 paketi

`BZT_Complete_Research_HPC_AI_Package.zip` tekshirildi. Asosiy topilmalar:

| Topilma | Holat |
|---|---|
| Matematika (30 bit, offset, 6.25%, Δ/2) | ✅ to'g'ri |
| `pack30` da guruh chegarasidan chiqish (data race) | ⚠️ topildi va tuzatildi |
| Baseline — vektor nusxalash, `uint32_scalar` avtovektorizatsiya | ⚠️ nomuvofiq |
| 6.25% hajm / 1.5–1.9x sekinlik | ✅ o'lchandi |
| Strukturali ma'lumotda `delta_varint` 3.7–4x yutadi | ✅ o'lchandi |
| 10x / 1000x da'volar | ❌ isbotlanmagan |

To'liq hisobot: [`docs/15`](docs/15-mustaqil-ekspertiza.md).
Tuzatilgan, ishga tushiriladigan kod: [`hpc/`](hpc/README.md).

### BZT-30 benchmark (bir soatlik stress-test)

Diapazon `10 000 000 000 .. 10 999 999 999`, 30-bit offset:

| Usul | bayt/qiymat | Yozish | O'qish |
|---|---|---|---|
| `uint32` (struct) | 4.00 | 48.4M/s | 28.4M/s |
| BZT-30 (Python) | 3.75 | 1.58M/s | 1.83M/s |
| **BZT-30 (C yadro)** | **3.75** | **95.2M/s** | **84.6M/s** |

Hajm `uint32` ga nisbatan **6.25%**, matn/JSON ga nisbatan **~3x**.
Python prototipi 15x sekin — C yadro esa bazadan 2–3x tez.
Batafsil: [`docs/14`](docs/14-bzt-30-benchmark.md).

### BST: yangi sanoq tizimi

| Ma'lumot | Matn | bit-pack | **BST** | Tejash |
|---|---|---|---|---|
| 10¹⁵ atrofida | 16.00 | 6.25 | **2.13** | **7.51x** |
| Uch langar | 16.00 | 6.38 | **2.87** | **5.58x** |

`1 000 000 000 000 001` → `A+1`. Grammatika, kanonik eng qisqa shakl va
binar format — `docs/13`.

### C tezligi

| Amal | Python | C | Tezlashish |
|---|---|---|---|
| 200k yozish | 0.186 s | 0.073 s | 2.5x |
| 200k o'qish | 0.144 s | 0.032 s | 4.5x |

### M-model (o'rganiladigan kodek)

| Ma'lumot | Model | Entropiya | Tejash |
|---|---|---|---|
| 90% nol baytlar | 1.23 bit | 1.26 bit | 6.49x |
| Zipf (1000 simvol) | 2.71 bit | 2.44 bit | 5.91x |
| Tekis tasodifiy | 8.03 bit | 7.99 bit | 1.00x |

Model entropiyaga 1–3% aniqlikda yetadi — «kompyuterni o'rgatish» ning
o'lchangan isboti.

### Cheksiz uzunlik

| Xona | Matn | B-kodek | Tejash |
|---|---|---|---|
| 14 | 14.00 | 5.89 | 2.38x |
| 100 | 100.00 | 41.73 | 2.40x |
| 1 000 | 1 000.00 | 416.20 | 2.40x |
| 5 000 | 5 000.00 | 2 081.00 | 2.40x |

Uzunlik oshsa ham tejash **2.41x** (nazariy chegara) da qoladi — algoritm
uzunlikka bog'liq emas.

### Trillion yozuv (10¹²)

| Usul | Jami | Tejash | Uzatish (1 Gbps) |
|---|---|---|---|
| text (JSON) | 13.89 TB | 1.00x | 30.87 h |
| **B-kodek** | **5.50 TB** | **2.53x** | **12.22 h** |
| S-son (ketma-ket) | 1.00 TB | 13.89x | 2.22 h |

## Nima bor

```
v6-kitob/                  6-nashr: jamlangan kitob (PDF) + tekshiruvlar (ZIP)
docs/
  01-tushuncha.md          g'oya: son = koordinata, B-son = manzil
  02-maqsad.md             M1–M7 o'lchanadigan maqsadlar
  03-matematik-asos.md     entropiya, aralash asos, 4 teorema
  04-yangi-sonlar.md       yangi sonlarning nomlari va ta'riflari
  05-korinish.md           birlashgan ko'rinishlar (ASCII sxemalar)
  06-realligi-isboti.md    teoremalar + o'lchov natijalari
  07-yol-xaritasi.md       v0.2 → v0.5
  08-mavjud-algoritmlar.md 14 ta algoritm bitta formulada
  09-trillion.md           cheksiz uzunlik, trillion masshtab, xarajat
  10-oyna.md               1.9 trillion son -> bitta katak (41 bit)
  11-100tb.md              100 TB: nima qisqaradi, nima yo'q
  12-bekzodjon-raqamlari.md «A+1» yozuvi, AI/GPU tahlili
  13-bst-sanoq-tizimi.md   yangi sanoq tizimi: grammatika, format, C, CP ID
  14-bzt-30-benchmark.md   bir soatlik benchmark + C taqqoslash
  15-mustaqil-ekspertiza.md  paket auditi: matematika, kod, HPC rejasi
  16-ygoabt.md             YGÖABT geometrik son belgisi
  17-vps-tajriba.md        birinchi tashqi mashina: natijalar + topilgan xatolar
  18-tezlik-va-hajm.md     hajm↔tezlik bog'lanishi, 10x qayerda mumkin
  19-gpu.md                4+ GPU: nima o'zgaradi, nima o'zgarmaydi
  20-solishtirish.md       zstd/lz4/gzip bilan o'lchovli taqqoslash
  Bekzodjon_Nazariyasi_BZT_1_0.pptx   taqdimot (13 slayd)
impl/
  bcodec.py                kodek (B-son, B-xona, B-token, S-son, I-son)
  bench.py                 asosiy benchmark
  compare.py               mavjud algoritmlar bilan taqqoslash
  scale.py                 trillion hisob-kitobi
  window.py                bitta oyna (100 mlrd .. 1.999 trln)
  model.py                 arifmetik koder + o'rganiladigan model
  symbolic.py              langar jadvali: «A+1» yozuvi
  notation.py              BST: nomlar, ifodalar, binar format
  cp_ids.py                CryptoPrince ID: 12 -> 5 bayt
  bpack.c + fastbits.py    C bit-packer (2.5-4.5x)
  bzt_benchmark.py         BZT-30 bir soatlik stress-test
hpc/                       tuzatilgan HPC paketi (C++/OpenMP + Python etalon)
glyph/                     YGÖABT: son → geometrik belgi (SVG/PNG) + testlar
expert/race_demo.cpp       data race ning deterministik isboti
  tests/                   58 test
codecs/                    BZT-30, BZT-L, BZT-QHCP kodeklari + 14 test
gns/                       BZT-GNS v0.1: 12-lik sonlar tarmoq ko'rinishida (prototip)
tools/book/                kitoblarni teradigan reportlab skriptlari
docs/en/                   inglizcha matematik yadro, 1 betlik xulosa, yuborish rejasi
docs/uz/murojaat/          murojaat xati, ilmiy annotatsiya, yuborish yo'riqnomasi (PDF/DOCX)
docs/uz/BIRJA_SINOVI.md    birjada sinov: aniqlik, tick chegarasi, komissiya (MD + PDF)
docs/uz/STRATEGIYA_SINOVI.md  10 sxema backtest: komissiya, IS/OOS, permutatsiya (MD + PDF)
docs/uz/PORTFEL_SINOVI.md      portfel sinovi: 10 juftlik, $100, tanlov, bootstrap (MD + PDF + ODS)
docs/arhiv/                2025–26 HPC paketi va nazariy qoralamalar (arxiv)
```

## Ishga tushirish

```bash
cd impl
python3 -m pytest -q      # 58 test
python3 bench.py          # asosiy o'lchov
python3 compare.py        # gzip/xz/Elias/Golomb/Gorilla bilan
python3 scale.py          # trillion hisobi
python3 window.py         # bitta oyna: 41 bit
python3 model.py          # o'rganiladigan model (entropiya)
python3 symbolic.py       # «A+1» yozuvi + siljishlarda hisoblash
python3 notation.py       # BST: A, A+1, A·1000+7
python3 cp_ids.py         # CryptoPrince ID qadoqlash
python3 bzt_benchmark.py --seconds 60   # BZT-30 tez tekshiruv

cd hpc && make && make test && make check   # HPC paketi: qurish + testlar
./run_local.sh 10000000 5                   # barcha datasetlar + tahlil

./verify.sh                                   # hammasi: testlar + hisob + rasm + C++
./experiments/run_experiment.sh <id> -- ./verify.sh   # muhit + log + hisobot
cd glyph && python3 hisob.py 10123456789      # hisob-kitob jadvali (qo'lda tekshiruv)
python3 hisob.py --batch                      # hajm jadvali (1e3 … 1e9)
python3 ygoabt.py --out-dir img               # belgilar + legenda + sxema
python3 poster.py                             # to'liq poster (1600x1200)
python3 demo_bzt.py                           # YGÖABT + BZT-30 birgalikda
```

## Halol chegara

Tasodifiy sonning (10¹³ gacha) eng kichik yo'qotishsiz hajmi — **44 bit = 5.5
bayt** (Shennon). Undan kichraytirish mumkin emas:

- tasodifiy sonlar uchun **2.5x** — maksimum;
- **10x** faqat struktura bo'lganda (ketma-ketlik, takrorlanish, format) —
  va u yerda 8–13.9x haqiqatan erishiladi.

Batafsil: [`docs/03-matematik-asos.md`](docs/03-matematik-asos.md),
[`docs/08-mavjud-algoritmlar.md`](docs/08-mavjud-algoritmlar.md),
[`docs/09-trillion.md`](docs/09-trillion.md).

## BZT-X — verified module set (v1.0)

`bztx/` is the verified layer: every claim below is produced by code in this repository and
stored in `bztx/results/*.json`. Start with the report:

- **`docs/en/BZT_X_FULL.pdf`** — whitepaper, audit, mathematics, company proposals, prior art (16 pages)
- `docs/en/BZT_X_WHITEPAPER.md` — what was measured, including what did **not** work
- `docs/en/BZT_X_AUDIT.md` — repository inventory, defect registry with severities
- `docs/en/BZT_X_MATH.md` — theorems, proofs, 13 machine checks
- `docs/en/BZT_X_PROPOSALS.md` — Tesla / SpaceX / xAI / Neuralink drafts (no company contact)
- `docs/en/BZT_X_PRIOR_ART.md` — prior art with arXiv identifiers
- `docs/en/bztx-v1.0.zip` — code + results + documents in one archive

```bash
python3 -m pytest bztx/tests -q      # 12 tests
python3 -m bztx.run_all --quick      # audit, math, thresholds, counter-tests, fuzz (~11 s)
python3 -m bztx.run_all              # + compression, vector, memory, adaptive (~31 s)
```

Headline, measured (4-byte formats, residual `d = 1-x`):

| format | 1 % error at | 10 % | 100 % |
|---|---|---|---|
| BZT-R32 | 3.6e-15 | 4.2e-16 | 4.9e-17 |
| float64 (8 B) | 3.6e-15 | 4.2e-16 | 4.9e-17 |
| posit32 | 7.7e-08 | 1.7e-08 | 1.7e-09 |
| takum32 (arXiv:2408.10594) | 7.7e-08 | 1.7e-08 | 1.7e-09 |
| float32 | 2.1e-06 | 1.6e-07 | 2.9e-08 |

**BZT-2L (two-layer codec), measured against ZFP at the same target error:**

| data | target | ZFP | BZT-2L |
|---|---|---|---|
| synthetic telemetry | 1 % | 4.00 | **18.93** |
| synthetic orbit | 1 % | 2.49 | **46.61** |
| OMNI2 Bz GSM (real, 2024) | 1 % | 6.08 | **7.74** |
| OMNI2 flow speed (real) | 1 % | 6.00 | **8.15** |
| OMNI2 flow pressure (real) | 1 % | **9.11** | 7.76 |
| sparse, 1e-6 | 1e-6 | **7.10** | 6.02 |

On real spacecraft data the residual error is 6.9x (Bz) and 16.6x (flow speed) smaller than
float32.

**Native kernel** (`bztx/native/bzt2l.c`, byte-identical to the Python reference, enforced by
tests), 1M values, median of 5: 224 MB/s encode, 347 MB/s decode on 4 threads (NumPy 32 / 22,
ZFP 294 / 242).

Two shipping modes, same target error (0.1 % of range), 4 threads:

| data | fast (zstd-3) | ratio (lzma-6) | ZFP |
|---|---|---|---|
| telemetry | **19.53x** 366/671 MB/s | 25.96x 18/395 | 5.33x 420/432 |
| counter-like | **1349x** 624/911 MB/s | 5797x 97/828 | 6.42x 480/541 |
| random | **6.62x** 341/671 MB/s | 6.80x 22/333 | 4.66x 372/297 |

Decode beats ZFP in every case; encode is within 8-13 % on two of three sets and faster on the
third.

The encoder also searches the **block size** (`encode_best`), which turned out to be its biggest
lever: at 1 % error telemetry goes 18.91x -> 31.89x (+69 %), gps 15.34x -> 32.39x (+111 %),
sparse 20.60x -> 26.83x (+30 %); long smooth series pick 16384, a counter-like ramp picks 1024.
Per-block bit width was measured and rejected: on the channel it targets it is 22 % worse.

**Real spacecraft** (JPL Horizons for Parker/Voyager 1/Moon, SatNOGS TLE + SGP4 for ISS and
GOES-16), 30 channels, median ratio against raw ZFP: 2.65x at 1 % allowed error, 1.86x at
0.1 %, 1.39x at 0.01 %, 1.32x at 0.001 %, 1.27x at 1e-6, 1.18x at 1e-7 - no crossover. Give
ZFP the same LZMA-6 stage BZT-2L uses and the picture holds at 1.54x / 1.30x / 1.09x / 1.12x
/ 1.14x / 1.09x; the difference between the two columns is the entropy stage, not the codec. At float32's own error we
need 0.69x of its bytes. With ground-station gaps (keep 10, drop 30) the ratio falls to 11.03x
at 1 % against ZFP's 6.99x, and LVLH attitude quaternions derived from the same real state
vectors code at 18-29x at 1 %.

Ten years of OMNI2 (2015-2024, ~87k hourly samples per channel) hold the same lead across
a full solar cycle: Bz_GSM 13.73x, N_p 13.48x, V_sw 13.85x, P_dyn 18.07x at 1 % error
(ZFP 7.59 / 8.26 / 6.02 / 8.84). A 6-bit exponent field was built and measured as the way
past the taper's 2^-32 floor: it costs exactly one bit per value and returns identical
sizes, so it is rejected.

Long spacecraft series (Parker and the Moon over a year at 1 h, Voyager 1 over ten years
at 1 d) hold the same picture: 25.69x / 17.84x / 66.44x at 1 % error against ZFP's
7.77x / 7.12x / 6.21x - the last one an easy near-linear ramp and labelled as such. The
exponent-stream idea from the bit accounting was measured too: splitting the base makes
every case 0.8-39 % worse, because the exponent is the largest part of it, not a constant.

Backends and containers: brotli-11 beats the published LZMA-6 envelope by 4 % (20.09x vs
19.37x at 1 % error) and zlib-9 is 3-20x faster for 8 % less, so the published numbers are
conservative. Putting all six channels of one object in a single compressed container is
worth +18-64 % for both codecs - ISS 29.20x, Voyager 36.72x - and leaves us 1.37-2.39x
ahead of ZFP with the same container advantage and the same entropy backend on both.

Bit accounting (`bztx/bitacct.py`) on those streams found two real defects in the tapered
hull code: block extremes decoded to half the block range (`frexp(0)`) and the mantissa
carry stepped into the smaller octave (0.4995 decoded as 0.125). Both are fixed in Python
and in the C kernel, with the kernel still byte-identical, and they are worth +48 % at 1 %
error - telemetry 18.91x -> 38.28x at block 1024, flow pressure 7.76x -> 10.32x, which
ended ZFP's last 1 % win on OMNI2.

The third defect was in the search, not the codec: `encode_best` scanned 9-18 bits and the
format rejected anything above 25, so a wide base was never tried and everything below 2^-20
fell into the residual layer by construction. The v1.5 crossover was that limit, not a
property of the codec. The search now bisects to 40 bits (verified against brute force) and
the envelope has no crossover.

What did **not** survive: the `10^9x` accumulation claim (≈3x in a realistic pipeline, and
stochastic rounding reaches the same order), the drift claim (bit-identical to float32 below ½),
and BZT-FY does not beat ZFP or int8 where the boundary is irrelevant. Three defects were found
and fixed (missing checksum, non-monotone key, takum carry across zero); one is open (NaN/Inf in
`bzt3/ring.py`). See `docs/en/BZT_X_AUDIT.md`.

## Litsenziya

Bitta litsenziya: **MIT**, [`LICENSE`](LICENSE) ga qarang.

U kodga ham, yozma matnga ham (`v6-kitob/` dagi kitoblar, `docs/` dagi maqolalar,
README'lar), rasmlarga ham tegishli — `CITATION.cff` ham shuni e'lon qiladi. Joylashtiring,
fork qiling, mahsulotga qo'shing; iqtibos ixtiyoriy, lekin manbani ko'rsatish odat.

`data/` dagi o'lchov ma'lumotlari NASA SPDF (OMNI2), JPL Horizons va SatNOGS TLE laridan
o'z shartlari bilan olingan; manba jadvali — [`bztx/README.uz.md`](bztx/README.uz.md).

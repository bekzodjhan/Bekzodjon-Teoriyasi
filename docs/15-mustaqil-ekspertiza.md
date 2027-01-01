# 15 · Mustaqil ilmiy ekspertiza: BZT 1.0 paketi

**Obyekt:** `BZT_Complete_Research_HPC_AI_Package.zip` (10 fayl) + oldingi
`BZT 1.0` taqdimoti va `bzt_one_hour_benchmark.py`.
**Rol:** mustaqil ekspert — maqtov emas, tekshiruv.
**Sana:** 2026-12-21.

## 0. Xulosa

| Savol | Javob |
|---|---|
| Matematika to'g'rimi? | ✅ Ha — 30 bit, offset, 6.25%, Δ/2 chegarasi |
| Kod ishlaydimi? | ⚠️ Ha, lekin **bitta jiddiy xato** bor (data race) |
| Yangi algoritm bormi? | ❌ Yo'q — bu offset + bit-packing |
| 10x / 1000x bormi? | ❌ Yo'q — o'lchov 6.25% hajm, 1.5–1.9x **sekinlik** |
| Paket ochiqmi? | ✅ Ha — o'zi ham «isbotlanmagan» deb yozgan |
| HPC tajribaga tayyormi? | ✅ Ha, tuzatilgandan keyin (`hpc/`) |

Paket **ilmiy jihatdan ochiq** yozilgan: README, `AI_CONTEXT.md` va
`BZT_THEORY.md` da da'volar to'g'ri chegaralangan. Muammo da'volarda emas —
**kodda** va **taqqoslash metodologiyasida**.

## 1. Paket inventari

| Fayl | Vazifasi | Baho |
|---|---|---|
| `README_UZ.md` | kirish, ogohlantirish | ✅ aniq |
| `AI_CONTEXT.md` | AI uchun topshiriq | ✅ juda yaxshi |
| `docs/BZT_THEORY.md` | matematik asos | ✅ to'g'ri |
| `docs/RESEARCH_PROTOCOL.md` | sinov rejasi | ✅ kuchli |
| `docs/HPC_GUIDE.md` | SLURM qo'llanma | ✅ yetarli |
| `docs/CSC_EMAIL_EN.txt` | CSC xati | ℹ️ ruxsat emas |
| `src/bzt_hpc.cpp` | C++/OpenMP benchmark | ⚠️ race + nomuvofiq baseline |
| `src/bzt_reference.py` | Python etalon | ✅ to'g'ri |
| `scripts/run_local.sh` | lokal | ⚠️ `-march` yo'q |
| `scripts/run_slurm.sh` | SLURM | ✅ ishlaydi |

## 2. Matematik tekshiruv

### 2.1 Isbotlangan (mustaqil tekshirildi)

1. **30 bit yetadi.** `2^29 = 536 870 912 < 10^9 ≤ 2^30 = 1 073 741 824`. ✅
2. **Offset — biyeksiya.** `k = N − 10^10`, `N = k + 10^10`, `k ∈ [0, 999 999 999]`. ✅
3. **6.25%.** `1 − 30/32 = 0.0625`. Bu **payload** uchun; sarlavha/padding bilan
   biroz kam. ✅ (paket ham shuni yozadi)
4. **Δ/2.** Uniform yaxlitlashda `|x − x̂| ≤ Δ/2`. ✅ (standart natija)
5. **5×6 glyph.** 30 bitni ko'rsatadi, lekin **axborotni kamaytirmaydi**. ✅

### 2.2 Aniqlashtirish kerak

- `b = ceil(log2(1 000 000 000)) = 30` — to'g'ri, lekin `ceil(log2(RANGE))`
  formulasi `RANGE = 2^k` bo'lganda `k` beradi, ya'ni 1e9 uchun 30.
  Umumiy holda `ceil(log2(count))` yozilishi kerak.
- «Har qanday diapazon» da'vosi yo'q — yaxshi. Lekin diapazon **metadata**
  talab qiladi: `BASE` va `BITS` saqlanmasa, dekodlash mumkin emas.
  Paket buni tan oladi, lekin benchmarkda hisobga olmaydi (32 bayt sarlavha
  qo'shildi — `hpc/` versiyasida).

### 2.3 Nazariy chegara

Har bir qiymat uchun entropiya `log2(10^9) ≈ 29.90 bit`. 30 bit — bu
chegaraga **0.1 bit** yaqin. Ya'ni BZT-30 amalda optimal: undan yaxshi
faqat **taqsimotga moslashgan** kod (masalan, delta + entropy coding)
bo'lishi mumkin. Bu muhim: **BZT-30 ni «yaxshilash» uchun joy deyarli yo'q**,
lekin **boshqa taqsimotlarda** boshqa usul yutadi.

## 3. Kod auditi

### 3.1 Kritik: `pack30` da guruh chegarasidan chiqish (data race)

**Fayl:** `src/bzt_hpc.cpp:18-47`.

Kod 4 qiymatni bir guruhga ajratadi: `4 × 30 = 120 bit = 15 bayt`.
Lekin har bir qiymat uchun **5 bayt** yoziladi:

```cpp
uint64_t p = bitpos + j * 30;      // j = 3 -> p = g*120 + 90
size_t byte = p / 8;               // = g*15 + 11
unsigned shift = p % 8;            // = 2
for (unsigned b = 0; b < 5; ++b)   // 5 bayt: 11,12,13,14,15
    out[byte + b] |= ...;          // byte 15 = KEYINGI guruhning 0-bayti!
```

`out[dst] |= x` — atomar bo'lmagan o'qish-o'zgartirish-yozish. Ikki thread
bir baytga bir vaqtda yozadi → **data race**.

**Deterministik isbot** (`expert/race_demo.cpp`):

```
CROSS-GROUP WRITE: group 0 value j=3 wrote byte 15, then group 1 value j=0 writes it again
CROSS-GROUP WRITE: group 1 value j=3 wrote byte 30, then group 2 value j=0 writes it again
...
crossings=16
```

**Amaliy ta'sir:** bu yerda 5-bayt har doim `0` bo'ladi (qiymat < 2^30),
shuning uchun ko'p hollarda natija buzilmaydi. 100 marta 8 thread bilan
yurgizilganda xato topilmadi — ya'ni bu **yashirin (latent) race**, har
doim namoyon bo'lmaydi. Lekin C++ xotira modeli bo'yicha bu **aniq
undefined behavior**; nosozlik ehtimoli nolga teng emas.

> Eslatma: ThreadSanitizer bu muhitda OpenMP uchun ko'p **false positive**
> beradi (libgomp barrierlarini ko'rmaydi), shuning uchun dalil sifatida
> `race_demo.cpp` ishlatildi.

**Tuzatish** (`hpc/bzt_hpc.cpp`): guruh = **8 qiymat = 240 bit = 30 bayt**
( baytga tekis bo'linadi), har bir qiymat faqat o'z baytlarini yozadi:

```cpp
const int nb = (sh + BITS + 7) / 8;   // 4 yoki 5, guruhdan chiqmaydi
```

### 3.2 Baseline nomuvofiqligi

- `base_enc = baseline = input` — bu **vektor nusxalash** (memcpy), kodlash emas.
  `uint32` saqlash uchun bu maqbul pastki chegara, lekin uni «encode» deb
  atash chalkash. `hpc/` versiyasida `uint32_memcpy` va `uint32_scalar` alohida.
- `uint32_scalar` GCC tomonidan **avtovektorizatsiya** qilinadi (2.1–2.7 G/s
  decode) — bu «scalar» narx emas. Hisobotda buni hisobga olish shart.

### 3.3 Hisobga olinmagan xarajatlar

- fayl sarlavhasi, indeks, padding, random access — yo'q (paket tan oladi);
- `hpc/` versiyasida 32 bayt sarlavha qo'shildi va `total_bytes` ustuni bor;
- peak RSS faqat `hpc/` versiyasida o'lchanadi.

### 3.4 OpenMP samaradorligi

50 mln qiymatda 4 thread faqat **1.15x** tezlik beradi (313 vs 273 M/s):
ish **xotira o'tkazish qobiliyati** bilan cheklangan (187 MB yozish).
Bu kutilgan natija, lekin «thread qo'shsam tezlashadi» degan umidni yo'q qiladi.

### 3.5 Kichik xatolar

| Joy | Muammo | Tuzatish |
|---|---|---|
| `main` | `std::stoull` istisno tashlaydi | try/catch yoki tekshiruv |
| `run_local.sh` | `-march=native` yo'q | qo'shildi |
| `pack30` | `acc_lo/acc_hi` ishlatilmaydi | olib tashlandi |
| `run_slurm.sh` | natijalarni yig'ish yo'q | `analyze.py` qo'shildi |

## 4. Mavjud algoritmlar bilan solishtirish

| Usul | Hajm (1e9 diapazon) | Kuchli tomoni | BZT-30 ga nisbatan |
|---|---|---|---|
| `uint32` | 4.00 B | eng tez (memcpy) | BZT 6.25% kichik, 1.5–1.9x sekin |
| `int64` | 8.00 B | universal | BZT 2.13x kichik |
| LEB128 varint | 5 B (1e9) | oddiy | BZT 1.33x kichik |
| **delta + varint** | 1.00 B (ketma-ket) | struktura | **BZT dan 3.75x kichik** |
| SIMD-BP128 / FastPFor | 3.75 B | tez | bir xil hajm, tezroq |
| zstd (uint32 baytlari) | ~3.9–4.0 B | umumiy | BZT dan katta |
| Gorilla (timestamp) | ~1–2 B | vaqt qatori | BZT dan kichik |
| **BZT-30** | **3.75 B** | sodda, O(1) | — |

**Muhim xulosa:** BZT-30 **uniform** taqsimotda yaxshi (entropiyaga 0.1 bit
yaqin), lekin **strukturali** ma'lumotda (ketma-ket, klaster, sparse)
`delta + varint` **3.7–4x** yutadi. Har qanday ilmiy taqqoslashda bu
baseline bo'lishi shart — `hpc/` versiyasida bor.

## 5. Lokal o'lchov natijalari (ochiq)

Muhit: 4 vCPU, 15 GB RAM, g++ 14.2, `-O3 -march=native`, OpenMP.

### 5.1 N = 50 000 000, uniform

| Usul | bayt/qiymat | Yozish M/s | O'qish M/s |
|---|---|---|---|
| `uint32_memcpy` | 4.000 | 460 | 459 |
| `bzt30_scalar` (1 thread) | 3.750 | 269 | 242 |
| `bzt30_omp` (4 thread) | 3.750 | 313 | 288 |

- hajm: **−6.25%**;
- tezlik: yozish **0.67x**, o'qish **0.53x** (ya'ni 1.5–1.9x sekin);
- OpenMP: **1.15x** (xotira bilan cheklangan).

### 5.2 N = 2 000 000 (barcha datasetlar)

| Dataset | Eng kichik | Tez yozish | Tez o'qish |
|---|---|---|---|
| uniform | bzt30 3.75 B | uint32 662 M/s | uint32 2 757 M/s* |
| sequential | **delta_varint 1.00 B** | delta 757 M/s | uint32 2 268 M/s* |
| clustered | bzt30 3.75 B | uint32 625 M/s | uint32 2 119 M/s* |
| lowcard | bzt30 3.75 B | uint32 655 M/s | uint32 2 435 M/s* |
| sparse | **delta_varint 1.08 B** | delta 667 M/s | uint32 2 163 M/s* |

\* avtovektorizatsiya natijasi; memcpy chegarasi ~500 M/s.

### 5.3 Qachon BZT-30 foyda beradi?

6.25% hajm uchun 50–85% ko'proq CPU vaqt to'lanadi. Demak:

```
foyda  <=>  (1 bayt I/O narxi) > 8..13 x (1 bayt CPU narxi)
```

Ya'ni **faqat I/O bilan cheklangan** tizimlarda (sekin disk, tarmoq,
arxiv, sovuq kesh) BZT-30 yutadi. Xotirada ishlaydigan hisoblashda yutqazadi.
Bu — aniq, tekshiriladigan mezon.

## 6. Superkompyuter tajribasi (tayyor)

### 6.1 Tadqiqot savollari

| # | Savol | O'lchov |
|---|---|---|
| RQ1 | BZT-30 to'liq fayl hajmini kamaytiradimi? | `total_bytes`, sarlavha bilan |
| RQ2 | Encode/decode throughput qanday? | Mval/s, GB/s |
| RQ3 | OpenMP qanday masshtablanadi? | 1,2,4,…,32 thread |
| RQ4 | Random access narxi? | ns/so'rov |
| RQ5 | Taqsimot natijani o'zgartiradimi? | 5 dataset |
| RQ6 | Geometriya hisoblashga foyda beradimi? | glyph vs bit-pack solishtirish |

### 6.2 Oldindan e'lon qilingan gipotezalar (pre-registration)

| # | Gipoteza | Rad etish mezoni |
|---|---|---|
| H1 | BZT-30 hajmni ≥6% kamaytiradi | <6% (sarlavha bilan) |
| H2 | BZT-30 tezligi uint32 dan ≥0.8x | <0.8x |
| H3 | OpenMP 32 threadda ≥3x tezlik | <3x |
| H4 | Strukturali ma'lumotda delta+varint yutadi | aksincha bo'lsa |

H4 ataylab «BZT ga qarshi» — bu confirmation bias ni oldini oladi.

### 6.3 Datasetlar

Sintetik (seed bilan): `uniform`, `sequential`, `clustered`, `lowcard`, `sparse`.
Real (litsenziyasi ochiq): OSM node ID, NYC TLC timestamp, Wikipedia
revision ID, genomic pozitsiya. Har biri uchun `sha256` va generator
parametrlari saqlanadi.

### 6.4 Metrikalar

payload, total (header+index), encode/decode Mval/s va GB/s, peak RSS,
random-access latency, xatolik (exact round-trip), energiya (RAPL bo'lsa).

### 6.5 Statistika

1 warmup + **10 o'lchov**; median, IQR, min/max; juftlashgan farq va
bootstrap 95% CI; CV > 10% bo'lsa takrorlash.

### 6.6 Resurs bahosi (N = 10^9)

| Element | Hajm |
|---|---|
| input `uint32` | 4.0 GB |
| packed 30-bit | 3.75 GB |
| decoded | 4.0 GB |
| padding + overhead | ~0.5 GB |
| **peak** | **~13–16 GB** |

32 core, 64 GB: bitta job ~3–5 daqiqa × 6 usul × 10 takror ≈ 20–30 daqiqa.
15 array vazifa (5 dataset × 3 N) parallel — jami ~1 soat. `run_slurm.sh` tayyor.

### 6.7 Artefaktlar

CSV (har job), `*.time` (`/usr/bin/time -v`), `summary.md` (`analyze.py`),
`sha256` fayllar, compiler/flags/CPU modeli bilan `metadata.json`.

## 7. Da'volar jadvali

| Da'vo | Holat | Dalil |
|---|---|---|
| 1 mlrd qiymat 30 bitga sig'adi | ✅ isbotlangan | matematik |
| Offset qaytariluvchan | ✅ isbotlangan | testlar + cross-check |
| 6.25% payload tejash | ✅ o'lchangan | 3.75 vs 4.00 B |
| 5×6 glyph 30 bitni ko'rsatadi | ✅ | `glyph_rows` |
| Δ/2 xatolik chegarasi | ✅ isbotlangan | standart |
| 10x tezlik | ❌ yo'q | o'lchov: 0.53–0.67x |
| 1000x siqish | ❌ yo'q | entropiya chegarasi |
| «Har qanday sonni 1 belgi» | ❌ yo'q | faqat langar bilan |
| Geometriya hisoblashni tezlashtiradi | ⚠️ isbotlanmagan | mexanizm yo'q |
| Universal siqish | ❌ yo'q | taqsimotga bog'liq |
| Patentga layoqatli yangilik | ⚠️ shubhali | standart bit-packing |

## 8. Tavsiyalar (prioritet bo'yicha)

1. **Race ni tuzatish** — `hpc/bzt_hpc.cpp` da qilindi; asl paketga ham
   ko'chirish shart (8 qiymat = 30 bayt).
2. **`delta_varint` ni baseline qilish** — usiz har qanday «yutuq»
   ilmiy jihatdan qabul qilinmaydi.
3. **To'liq hajmni hisoblash** — sarlavha, indeks, padding bilan.
4. **I/O-bound stsenariyni o'lchash** — BZT-30 faqat shu yerda yutadi;
   `fio`/`dd` bilan sekin diskda test.
5. **10x/1000x da'volarini olib tashlash** — yoki aniq shart bilan yozish.
6. **SIMD-BP128 bilan solishtirish** — bir xil hajm, tezroq; BZT ning
   afzalligi faqat soddalik bo'lib qoladi.
7. **Yangilik izlash** — agar maqsad ilmiy natija bo'lsa, bit-packing dan
   tashqariga chiqish kerak: masalan, o'rganiladigan langar jadvali
   (bizning `impl/notation.py`, 7.5x) yoki geometrik matritsa ustida
   haqiqiy amal (transpose + SIMD).

## 9. Qanday ishga tushirish

```bash
cd hpc
make && make test && make check     # qurish + testlar + bayt-aniqligi
./run_local.sh 10000000 5           # lokal to'liq tajriba
sbatch run_slurm.sh                 # superkompyuter (15 vazifa)
python3 analyze.py results/*.csv --out results/summary.md
```

## 10. Yakuniy baho

BZT 1.0 — **ochiq muhandislik prototipi**, yangi nazariya emas.
Uning qiymati: (a) intizomli o'lchov madaniyati, (b) aniq spetsifikatsiya,
(c) HPC ga tayyor tajriba. Uning chegarasi: **6.25% hajm, 1.5–1.9x sekinlik**,
strukturali ma'lumotda delta+varint dan yutqazish.

Ilmiy natija uchun keyingi qadam — **bit-packing dan tashqariga chiqish**:
langar jadvali, taqsimotga moslashgan kod yoki geometrik amal. Aks holda
ish «standart usulni yaxshi hujjatlashtirish» bo'lib qoladi — bu ham foydali,
lekin bu yangi nazariya emas.
